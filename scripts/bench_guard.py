#!/usr/bin/env python3
"""One benchmark at a time per machine, and a record of how busy the machine was.

Every timing harness in `scripts/` runs through this module:

    if __name__ == "__main__":
        raise SystemExit(bench_guard.main("perf_gate", main))

`main()` does three things around the harness:

1. **Lock.** Takes an exclusive `flock` on `~/.cache/vepo-bench/lock`. If another harness
   holds it, this one waits (default) or exits with status 75 (`VEPO_BENCH_LOCK=refuse`).
   It then also waits for harness processes that predate the lock (found in `ps`).
   A harness started by another harness (`dogfood_suite.py` runs `compare.py`) shares its
   parent's lock.
2. **Load record.** Samples load average, swap in use and free disk at the start and end
   of the run. A harness embeds it in its results with `bench_guard.record()`. Every run
   is also appended to `~/.cache/vepo-bench/runs.jsonl`.
3. **Noisy flag.** A run is `noisy` if the 1-minute load average was above half the
   cores when it started, or above half the cores plus the harness's own parallelism when
   it ended. `render_bench.py` refuses noisy results, so they can't reach docs/ or the
   README.

Environment:
  VEPO_BENCH_LOCK=wait|refuse   what to do when the lock is held (default: wait)
  VEPO_BENCH_LOCK_TIMEOUT=SECS  give up waiting after this long (default: no limit)
  VEPO_BENCH_DIR=PATH           directory of the lock and run log (default: ~/.cache/vepo-bench)
  VEPO_BENCH_NOISY_LOAD=FRAC    noisy threshold as a fraction of the cores (default: 0.5)

The lock is per machine: a VM has its own home directory, so it does not exclude runs on
its host. Stop the VM, or don't benchmark on both at once.
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable

# Scripts that take the lock. Running processes are searched for these names to find runs
# started from a checkout that predates the lock.
HARNESSES = (
    "agent_e2e_bench",
    "agent_workload_bench",
    "bench",
    "bench_parallel",
    "compare",
    "dogfood_suite",
    "git_workflow_bench",
    "merge_replay_bench",
    "oss_workflow_qa",
    "perf_gate",
    "qa_pipeline",
    "run_overhead",
)
_PGREP = r"[Pp]ython[^ ]* .*[/ ](" + "|".join(HARNESSES) + r")\.py"

EXIT_LOCKED = 75  # EX_TEMPFAIL: try again later
_POLL_S = 2.0
_OWNER_ENV = "VEPO_BENCH_LOCK_OWNER"

_session: "Session | None" = None


class LockHeld(RuntimeError):
    pass


def bench_dir() -> Path:
    return Path(os.environ.get("VEPO_BENCH_DIR") or Path.home() / ".cache" / "vepo-bench")


def noisy_fraction() -> float:
    return float(os.environ.get("VEPO_BENCH_NOISY_LOAD", "0.5"))


# --------------------------------------------------------------------------- load


def swap_used_mb() -> float | None:
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True).stdout
            m = re.search(r"used = ([0-9.]+)([KMG])", out)
            if not m:
                return None
            return round(float(m.group(1)) * {"K": 1 / 1024, "M": 1, "G": 1024}[m.group(2)], 1)
        fields = {}
        for line in Path("/proc/meminfo").read_text().splitlines():
            key, _, rest = line.partition(":")
            fields[key] = int(rest.split()[0])
        return round((fields["SwapTotal"] - fields["SwapFree"]) / 1024, 1)
    except (OSError, KeyError, ValueError, IndexError):
        return None


def disk_free_gb(path: Path) -> float | None:
    p = path
    while not p.exists() and p != p.parent:
        p = p.parent
    try:
        return round(shutil.disk_usage(p).free / 1e9, 2)
    except OSError:
        return None


def snapshot(disk_paths: list[Path]) -> dict:
    snap: dict = {"time": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    try:
        snap["loadavg"] = [round(x, 2) for x in os.getloadavg()]
    except OSError:
        snap["loadavg"] = None
    snap["swap_used_mb"] = swap_used_mb()
    snap["disk_free_gb"] = {str(p): disk_free_gb(p) for p in disk_paths}
    return snap


def judge(start: dict, end: dict | None, cpus: int, own_load: float, fraction: float) -> list[str]:
    """Reasons this run is noisy; empty means quiet."""
    reasons = []
    limit = cpus * fraction
    if start.get("loadavg") and start["loadavg"][0] > limit:
        reasons.append(f"load {start['loadavg'][0]:.2f} at start is above {limit:.1f} ({fraction:g} x {cpus} cores)")
    if end and end.get("loadavg") and end["loadavg"][0] > limit + own_load:
        reasons.append(
            f"load {end['loadavg'][0]:.2f} at end is above {limit + own_load:.1f} "
            f"({fraction:g} x {cpus} cores + {own_load:g} for the harness itself)"
        )
    return reasons


# --------------------------------------------------------------------------- lock


def _ancestors(pid: int) -> set[int]:
    seen = set()
    while pid > 1 and pid not in seen:
        seen.add(pid)
        out = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        if not out.isdigit():
            break
        pid = int(out)
    return seen


def _processes() -> list[tuple[int, str]]:
    """(pid, command line) of every process. Two `-o` options, because BSD `ps` reads
    `pid=,args=` as one column with a header."""
    out = subprocess.run(["ps", "-ax", "-o", "pid=", "-o", "args="], capture_output=True, text=True).stdout
    procs = []
    for line in out.splitlines():
        pid, _, args = line.strip().partition(" ")
        if pid.isdigit():
            procs.append((int(pid), args.strip()))
    return procs


def other_harnesses() -> list[str]:
    """`pid command` of running harnesses that are not this process or its ancestors: what
    `pgrep -f git_workflow_bench` finds, minus shells and editors that only mention one."""
    pattern = re.compile(os.environ.get("VEPO_BENCH_PGREP", _PGREP))  # overridden by the tests
    mine = _ancestors(os.getpid())
    found = []
    for pid, args in _processes():
        if pid in mine or not pattern.search(args):
            continue
        # Count only Python processes, not `bash -c "python3 scripts/perf_gate.py; ..."`.
        if "python" in os.path.basename(args.split(" ", 1)[0]).lower():
            found.append(f"{pid} {args}"[:200])
    return found


def _holder(path: Path) -> str:
    try:
        info = json.loads(path.read_text())
        return f"{info['harness']} (pid {info['pid']}, started {info['started']})"
    except (OSError, ValueError, KeyError):
        return "another benchmark"


def _inherited(path: Path) -> bool:
    """True when a parent harness already holds the lock for us."""
    owner = os.environ.get(_OWNER_ENV, "")
    if not owner.isdigit() or int(owner) not in _ancestors(os.getpid()):
        return False
    try:
        return json.loads(path.read_text()).get("pid") == int(owner)
    except (OSError, ValueError):
        return False


class Lock:
    def __init__(self, harness: str, path: Path | None = None):
        self.harness = harness
        self.path = path or bench_dir() / "lock"
        self.fd: int | None = None
        self.waited_s = 0.0
        self.inherited = False

    def acquire(self, mode: str | None = None, timeout: float | None = None, log=sys.stderr) -> "Lock":
        mode = mode or os.environ.get("VEPO_BENCH_LOCK", "wait")
        if mode not in ("wait", "refuse"):
            raise ValueError(f"VEPO_BENCH_LOCK must be 'wait' or 'refuse', not {mode!r}")
        if timeout is None and os.environ.get("VEPO_BENCH_LOCK_TIMEOUT"):
            timeout = float(os.environ["VEPO_BENCH_LOCK_TIMEOUT"])
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if _inherited(self.path):
            self.inherited = True
            return self
        t0 = time.monotonic()
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        told = False
        try:
            while True:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    blocker = None
                except BlockingIOError:
                    blocker = f"{_holder(self.path)} holds {self.path}"
                if blocker is None:
                    # Runs from a checkout without the lock: wait for them while holding it,
                    # so no newer harness starts in between.
                    old = other_harnesses()
                    if not old:
                        break
                    blocker = "a benchmark that predates the lock is running: " + "; ".join(old)
                    fcntl.flock(fd, fcntl.LOCK_UN)
                waited = time.monotonic() - t0
                if mode == "refuse" or (timeout is not None and waited >= timeout):
                    raise LockHeld(blocker)
                if not told:
                    print(f"[bench_guard] waiting: {blocker}", file=log, flush=True)
                    told = True
                time.sleep(_POLL_S)
        except BaseException:
            os.close(fd)
            raise
        self.fd = fd
        self.waited_s = round(time.monotonic() - t0, 1)
        os.ftruncate(fd, 0)
        os.pwrite(fd, json.dumps({
            "harness": self.harness, "pid": os.getpid(), "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }).encode() + b"\n", 0)
        os.environ[_OWNER_ENV] = str(os.getpid())
        return self

    def release(self) -> None:
        if self.fd is None:
            return
        os.ftruncate(self.fd, 0)
        fcntl.flock(self.fd, fcntl.LOCK_UN)
        os.close(self.fd)
        self.fd = None
        os.environ.pop(_OWNER_ENV, None)


# --------------------------------------------------------------------------- session


class Session:
    def __init__(self, harness: str, own_load: float = 1.0, disk_paths: list[Path] | None = None):
        self.harness = harness
        self.own_load = own_load
        self.cpus = os.cpu_count() or 1
        self.disk_paths = [bench_dir(), Path(tempfile.gettempdir()), *(disk_paths or [])]
        self.lock = Lock(harness)
        self.start: dict | None = None

    def begin(self) -> "Session":
        self.lock.acquire()
        self.start = snapshot(self.disk_paths)
        for why in judge(self.start, None, self.cpus, self.own_load, noisy_fraction()):
            print(f"[bench_guard] noisy: {why}. Results from this run can't be published.", file=sys.stderr, flush=True)
        return self

    def watch_disk(self, path: Path) -> None:
        """Also record free space on the volume holding `path` (the work directory)."""
        path = Path(path)
        if path not in self.disk_paths:
            self.disk_paths.append(path)
            self.start["disk_free_gb"][str(path)] = disk_free_gb(path)

    def record(self) -> dict:
        """The load record so far, with `end` sampled now. Embed it in the results file."""
        end = snapshot(self.disk_paths)
        fraction = noisy_fraction()
        reasons = judge(self.start, end, self.cpus, self.own_load, fraction)
        return {
            "harness": self.harness,
            "cpus": self.cpus,
            "start": self.start,
            "end": end,
            "lock": {"path": str(self.lock.path), "waited_s": self.lock.waited_s, "inherited": self.lock.inherited},
            "noisy_threshold": {"load_per_cpu": fraction, "own_load": self.own_load},
            "noisy": bool(reasons),
            "noisy_reasons": reasons,
        }

    def finish(self, status: object = None) -> dict:
        rec = self.record()
        rec["exit"] = status if isinstance(status, int) or status is None else str(status)
        try:
            with open(bench_dir() / "runs.jsonl", "a") as fh:
                fh.write(json.dumps(rec) + "\n")
        except OSError:
            pass
        self.lock.release()
        s, e = rec["start"], rec["end"]
        print(
            f"[bench_guard] {self.harness}: load {s['loadavg']} -> {e['loadavg']}, "
            f"swap {s['swap_used_mb']} -> {e['swap_used_mb']} MB, "
            + ("NOISY (" + "; ".join(rec["noisy_reasons"]) + ")" if rec["noisy"] else "quiet"),
            file=sys.stderr, flush=True,
        )
        return rec


def current() -> Session | None:
    return _session


def record() -> dict | None:
    """Load record of the running session, or None when the harness was imported, not run."""
    return _session.record() if _session else None


def watch_disk(path: Path) -> None:
    if _session:
        _session.watch_disk(path)


def refuse_noisy(meta: dict, source: str, allow: bool = False) -> str | None:
    """For renderers: the reason `meta` (a results file's metadata) must not be published,
    or None. Results written before the load record existed carry no flag and pass."""
    load = meta.get("load") or {}
    if not load.get("noisy") or allow:
        return None
    return f"{source}: noisy run ({'; '.join(load.get('noisy_reasons', []))})"


def main(harness: str, fn: Callable[[], object], own_load: float = 1.0) -> object:
    """Run `fn` (a harness's main) under the lock with a load record. Returns its result."""
    global _session
    # `--help` and usage errors should not wait for a lock.
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        return fn()
    session = Session(harness, own_load)
    try:
        session.begin()
    except LockHeld as exc:
        print(f"[bench_guard] not starting {harness}: {exc}", file=sys.stderr)
        return EXIT_LOCKED
    _session = session
    status: object = "error"
    try:
        status = fn()
        return status
    except SystemExit as exc:
        status = exc.code
        raise
    finally:
        _session = None
        session.finish(status)


if __name__ == "__main__":
    # `python3 scripts/bench_guard.py`: show who holds the lock and how busy the machine is.
    path = bench_dir() / "lock"
    held = False
    try:
        fd = os.open(path, os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            held = True
        os.close(fd)
    except OSError:
        pass
    print(json.dumps({
        "lock": str(path),
        "held_by": _holder(path) if held else None,
        "other_harnesses": other_harnesses(),
        "now": snapshot([bench_dir()]),
        "cpus": os.cpu_count(),
        "noisy_now": judge(snapshot([]), None, os.cpu_count() or 1, 1.0, noisy_fraction()),
    }, indent=2))
