#!/usr/bin/env python3
"""One benchmark at a time per machine, and a record of how busy the machine was.

Every timing harness in `scripts/` runs through this module:

    if __name__ == "__main__":
        raise SystemExit(bench_guard.main("perf_gate", main))

`main()` does three things around the harness:

1. **Lock.** Takes an exclusive `flock` on `~/.cache/vepo-bench/lock`. If another harness
   holds it, this one waits (default) or exits with status 75 (`VEPO_BENCH_LOCK=refuse`).
   It then also waits for harness processes that predate the lock: Python processes
   running one of this repository's harness scripts (from any checkout of it, told by
   the script's path) that have not registered with the lock. A harness registers in
   `~/.cache/vepo-bench/participants/` before it first asks for the lock, so one that
   is only waiting is never mistaken for a running benchmark.
   A harness started by another harness (`dogfood_suite.py` runs `compare.py`) shares its
   parent's lock.
2. **Load record.** Samples load average, swap in use and free disk at the start and end
   of the run. A harness embeds it in its results with `bench_guard.record()`. Every run
   is also appended to `~/.cache/vepo-bench/runs.jsonl`.
3. **Noisy flag.** A run is `noisy` if its valid 1-minute load average was above the
   configured fraction of the cores when it started, or above that threshold plus the
   harness's own parallelism when it ended. Missing or invalid measurements and invalid
   thresholds are recorded as noisy reasons. `render_bench.py` refuses noisy results,
   so they can't reach docs/ or the README.

Environment:
  VEPO_BENCH_LOCK=wait|refuse   what to do when the lock is held (default: wait)
  VEPO_BENCH_LOCK_TIMEOUT=SECS  give up waiting after this long (default: no limit)
  VEPO_BENCH_DIR=PATH           directory of the lock and run log (default: ~/.cache/vepo-bench)
  VEPO_BENCH_NOISY_LOAD=FRAC    noisy threshold as a fraction of the cores (default: 0.5)
  VEPO_BENCH_LEGACY_ROOT=PATH   only look for pre-lock runs of scripts under PATH (the tests)

The lock is per machine: a VM has its own home directory, so it does not exclude runs on
its host. Stop the VM, or don't benchmark on both at once.
"""

from __future__ import annotations

import fcntl
import json
import math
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

EXIT_LOCKED = 75  # EX_TEMPFAIL: try again later
_POLL_S = 2.0
_OWNER_ENV = "VEPO_BENCH_LOCK_OWNER"

_session: "Session | None" = None


class LockHeld(RuntimeError):
    pass


def bench_dir() -> Path:
    return Path(os.environ.get("VEPO_BENCH_DIR") or Path.home() / ".cache" / "vepo-bench")


def tilde(path: object) -> str:
    """`path` with the home directory written as `~`, so records don't carry a user name."""
    home, text = str(Path.home()), str(path)
    return "~" + text[len(home):] if text == home or text.startswith(home + os.sep) else text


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
    snap["disk_free_gb"] = {tilde(p): disk_free_gb(p) for p in disk_paths}
    return snap


def judge(start: dict, end: dict | None, cpus: int, own_load: float, fraction: float) -> list[str]:
    """Reasons this run is noisy; empty means quiet."""
    reasons: list[str] = []

    def finite_nonnegative(value: object) -> bool:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        if isinstance(value, int):
            return value >= 0
        try:
            return math.isfinite(value) and value >= 0
        except (OverflowError, TypeError, ValueError):
            return False

    def read_load(snap: object, label: str) -> object | None:
        if not isinstance(snap, dict):
            reasons.append(f"{label} load measurement is missing or malformed")
            return None
        values = snap.get("loadavg")
        if not isinstance(values, (list, tuple)) or not values:
            reasons.append(f"{label} load measurement is missing or malformed")
            return None
        value = values[0]
        if not finite_nonnegative(value):
            reasons.append(f"{label} one-minute load is invalid (must be a finite nonnegative number)")
            return None
        return value

    start_load = read_load(start, "start")
    end_load = read_load(end, "end") if end is not None else None

    valid_cpus = isinstance(cpus, int) and not isinstance(cpus, bool) and cpus > 0
    if not valid_cpus:
        reasons.append("invalid cpu count (must be a positive integer)")
    if not finite_nonnegative(fraction):
        reasons.append("invalid load fraction (must be a finite nonnegative number)")
    if not finite_nonnegative(own_load):
        reasons.append("invalid harness load (must be a finite nonnegative number)")

    limit = end_limit = None
    if valid_cpus and finite_nonnegative(fraction):
        try:
            limit = cpus * fraction
            if not math.isfinite(limit):
                raise OverflowError
        except (OverflowError, TypeError, ValueError):
            reasons.append("load threshold overflowed")
        if limit is not None and finite_nonnegative(own_load):
            try:
                end_limit = limit + own_load
                if not math.isfinite(end_limit):
                    raise OverflowError
            except (OverflowError, TypeError, ValueError):
                reasons.append("end load threshold overflowed")

    def shown(value: object, places: int) -> str:
        try:
            return f"{value:.{places}f}"
        except (OverflowError, ValueError):
            return str(value)

    if start_load is not None and limit is not None and start_load > limit:
        reasons.append(
            f"load {shown(start_load, 2)} at start is above {shown(limit, 1)} "
            f"({fraction:g} x {cpus} cores)"
        )
    if end is not None and end_load is not None and end_limit is not None and end_load > end_limit:
        reasons.append(
            f"load {shown(end_load, 2)} at end is above {shown(end_limit, 1)} "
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


def _cwd(pid: int) -> str | None:
    """Working directory of another process of this user, or None."""
    try:
        if sys.platform.startswith("linux"):
            return os.readlink(f"/proc/{pid}/cwd")
        out = subprocess.run(["lsof", "-a", "-d", "cwd", "-p", str(pid), "-Fn"], capture_output=True, text=True).stdout
    except OSError:
        return None
    return next((line[1:] for line in out.splitlines() if line.startswith("n/")), None)


def harness_script(pid: int, args: str) -> Path | None:
    """The harness script of this repository that the command line `args` is running, or
    None. "This repository" is any checkout of it: the script is `scripts/<harness>.py`
    beside a `crates/vepo-cli` directory. A `bench.py` or `compare.py` anywhere else on
    the machine is somebody else's."""
    tokens = args.split(" ")
    if "python" not in os.path.basename(tokens[0]).lower():
        return None  # not `bash -c "python3 scripts/perf_gate.py; ..."`, not an editor
    script = None
    for tok in tokens[1:]:
        if tok in ("-c", "-m"):
            return None
        if tok and not tok.startswith("-"):
            script = tok
            break
    if script is None or not script.endswith(".py") or os.path.basename(script)[:-3] not in HARNESSES:
        return None
    path = Path(script)
    if not path.is_absolute():
        cwd = _cwd(pid)
        if cwd is None:
            return None
        path = Path(cwd) / path
    try:
        path = path.resolve()
    except OSError:
        return None
    if path.parent.name != "scripts" or not (path.parent.parent / "crates" / "vepo-cli").is_dir():
        return None
    root = os.environ.get("VEPO_BENCH_LEGACY_ROOT")
    if root and Path(root).resolve() not in path.parents:
        return None
    return path


# Harnesses register here before they first ask for the lock and until they release it.
def _participants_dir() -> Path:
    return bench_dir() / "participants"


def _register() -> None:
    try:
        _participants_dir().mkdir(parents=True, exist_ok=True)
        (_participants_dir() / str(os.getpid())).write_text(time.strftime("%Y-%m-%dT%H:%M:%S%z") + "\n")
    except OSError:
        pass


def _unregister() -> None:
    try:
        (_participants_dir() / str(os.getpid())).unlink()
    except OSError:
        pass


def participants() -> set[int]:
    """Pids of the harnesses holding or waiting for the lock. Entries of dead processes
    are removed."""
    alive = set()
    try:
        entries = list(_participants_dir().iterdir())
    except OSError:
        return alive
    for entry in entries:
        if not entry.name.isdigit():
            continue
        try:
            os.kill(int(entry.name), 0)
            alive.add(int(entry.name))
        except ProcessLookupError:
            try:
                entry.unlink()
            except OSError:
                pass
        except PermissionError:  # alive, another user's
            alive.add(int(entry.name))
    return alive


def other_harnesses() -> list[str]:
    """`pid command` of benchmarks running outside the lock: Python processes running one
    of this repository's harness scripts that are not this process, its ancestors, or a
    harness that holds or is waiting for the lock."""
    mine = _ancestors(os.getpid())
    known = participants()
    found = []
    for pid, args in _processes():
        if pid in mine or pid in known:
            continue
        if harness_script(pid, args) is not None:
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
        # Before the first attempt, so no other harness ever sees this one as a
        # benchmark running outside the lock while it is only waiting.
        _register()
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o644)
        told = None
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
                if blocker != told:  # say so again when what it waits for changes
                    print(f"[bench_guard] waiting: {blocker}", file=log, flush=True)
                    told = blocker
                time.sleep(_POLL_S)
        except BaseException:
            os.close(fd)
            _unregister()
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
        _unregister()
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
            self.start["disk_free_gb"][tilde(path)] = disk_free_gb(path)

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
            "lock": {"path": tilde(self.lock.path), "waited_s": self.lock.waited_s, "inherited": self.lock.inherited},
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


def main(harness: str, fn: Callable[[], object], own_load: float = 1.0, usage: str | None = None) -> object:
    """Run `fn` (a harness's main) under the lock with a load record. Returns its result.

    `--help` should not wait for a lock: a harness with an argument parser prints its help
    from `fn` and exits. A harness without one passes `usage`, which is printed instead,
    because calling its `fn` would run the whole benchmark outside the lock."""
    global _session
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        if usage is not None:
            print(usage.strip())
            return 0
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
