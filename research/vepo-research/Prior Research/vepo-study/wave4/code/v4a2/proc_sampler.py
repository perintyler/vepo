#!/usr/bin/env python3
"""Process-tree sampling shared by the benchmark harnesses.

A harness can ask the operating system what a child it waited for cost (`os.wait4`). It
cannot ask that about a process the tool left running: a lease daemon, a detached index
build, a file monitor. Those are found by sampling the process table.

`snapshot()` reads the process table once: `/proc` on Linux, `ps` elsewhere.

`TreeTracker` is fed snapshots and keeps, for one measured window:

* the peak of the summed resident memory of the root's descendants plus the tool's
  detached processes;
* the CPU time used by the detached processes (the root's descendants are the caller's to
  account for: it waits for them);
* when the detached processes went quiet, and their resident memory at that point.

`Sampler` runs a tracker on a background thread while the measured commands run, then
waits, on the caller's thread, for the detached processes to go quiet.

`PeakRss` is the context manager `agent_e2e_bench.py` has always used, on top of the same
tracker.

Resolution: CPU time is read in 10 ms units (`ps`) or clock ticks (`/proc`). A process that
starts and exits between two samples is not seen at all.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

INTERVAL_S = 0.1
# Quiet: over a window this long, the detached processes together used less than this
# fraction of one core.
QUIET_WINDOW_S = 0.5
QUIET_CPU_FRACTION = 0.05

_PS = ["ps", "-ax", "-o", "pid=", "-o", "ppid=", "-o", "rss=", "-o", "time=", "-o", "args="]
_PS_CMD = " ".join(_PS)


class SamplerUnavailable(RuntimeError):
    """The process table can't be read on this platform."""


@dataclass(frozen=True)
class Proc:
    ppid: int
    rss_kb: int
    cpu_s: float  # user + system, cumulative since the process started
    cmd: str


def parse_cpu(text: str) -> float:
    """`ps` CPU time: `[[dd-]hh:]mm:ss[.cc]`."""
    days = 0
    if "-" in text:
        d, text = text.split("-", 1)
        days = int(d)
    seconds = 0.0
    for part in text.split(":"):
        seconds = seconds * 60 + float(part)
    return days * 86400 + seconds


def parse_ps(out: str) -> dict[int, Proc]:
    procs = {}
    for line in out.splitlines():
        parts = line.split(None, 4)
        if len(parts) < 4:
            continue
        try:
            pid, ppid, rss, cpu = int(parts[0]), int(parts[1]), int(parts[2]), parse_cpu(parts[3])
        except ValueError:
            continue
        cmd = parts[4] if len(parts) > 4 else ""
        if cmd.startswith(_PS_CMD):  # the sample itself
            continue
        procs[pid] = Proc(ppid, rss, cpu, cmd)
    return procs


def parse_proc_stat(stat: str, ticks: int, page_kb: float) -> tuple[int, int, float, str]:
    """(ppid, rss_kb, cpu_s, comm) from the text of `/proc/<pid>/stat`."""
    head, _, rest = stat.rpartition(") ")  # the command name may contain spaces and parentheses
    fields = rest.split()
    comm = head.partition("(")[2]
    # After the name: state ppid pgrp session tty tpgid flags minflt cminflt majflt cmajflt
    # utime stime ... (rss is field 24 of the whole line, index 21 here).
    return int(fields[1]), int(int(fields[21]) * page_kb), (int(fields[11]) + int(fields[12])) / ticks, comm


def _snapshot_procfs() -> dict[int, Proc]:
    ticks = os.sysconf("SC_CLK_TCK")
    page_kb = os.sysconf("SC_PAGE_SIZE") / 1024
    procs = {}
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        try:
            ppid, rss, cpu, comm = parse_proc_stat(Path(f"/proc/{entry}/stat").read_text(), ticks, page_kb)
            cmd = Path(f"/proc/{entry}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except (OSError, ValueError, IndexError):
            continue  # exited while we were reading
        procs[int(entry)] = Proc(ppid, rss, cpu, cmd or comm)
    return procs


def snapshot() -> dict[int, Proc]:
    """Every process: pid -> Proc. Raises SamplerUnavailable where that can't be had."""
    try:
        if sys.platform.startswith("linux") and os.path.isdir("/proc/self"):
            return _snapshot_procfs()
        p = subprocess.run(_PS, capture_output=True, text=True)
    except OSError as exc:
        raise SamplerUnavailable(str(exc)) from exc
    procs = parse_ps(p.stdout)
    if p.returncode != 0 or not procs:
        raise SamplerUnavailable(f"ps exited {p.returncode}: {p.stderr.strip()[:200]}")
    return procs


def descendants(procs: dict[int, Proc], root: int) -> set[int]:
    kids: dict[int, list[int]] = {}
    for pid, p in procs.items():
        kids.setdefault(p.ppid, []).append(pid)
    out: set[int] = set()
    todo = [root]
    while todo:
        for kid in kids.get(todo.pop(), ()):
            if kid not in out:
                out.add(kid)
                todo.append(kid)
    return out


def ancestors(procs: dict[int, Proc], pid: int) -> set[int]:
    out: set[int] = set()
    while pid in procs and pid not in out:
        out.add(pid)
        pid = procs[pid].ppid
    return out


Match = Callable[[int, Proc], bool]


class TreeTracker:
    """Accumulates snapshots for one measured window.

    Tracked processes are the descendants of `root`, anything that was once a descendant
    and has been re-parented since (a daemon that detached), any other process `match`
    accepts, and the descendants of those. `root` and its ancestors are never tracked.
    Detached means tracked but not below `root`: nobody will wait for it, so its CPU time
    is counted here.
    """

    def __init__(self, root: int, match: Match | None = None, baseline: dict[int, Proc] | None = None):
        self.root = root
        self.match = match or (lambda pid, proc: False)
        self.baseline = baseline or {}
        self.seen: set[int] = set()  # every pid tracked so far
        self.first_cpu: dict[int, float] = {}
        self.last_cpu: dict[int, float] = {}
        # Detached accounting is stored as accumulated lifetime deltas.  Keep the
        # last raw counter separately so a counter reset starts a fresh lifetime.
        self.detached_raw: dict[int, float] = {}
        self.peak_rss_kb = 0
        self.samples = 0
        # (time, CPU seconds used by detached processes so far, live detached count, their RSS)
        self.history: list[tuple[float, float, int, int]] = []

    def detached_cpu_s(self) -> float:
        return sum(self.last_cpu.values())

    def observe(self, procs: dict[int, Proc], now: float) -> None:
        skip = ancestors(procs, self.root)
        # A malformed/cyclic process table can make a descendant walk return the
        # root or one of its ancestors.  Those processes belong to the harness.
        tree = descendants(procs, self.root) - skip
        detached: set[int] = set()
        for pid, p in procs.items():
            if pid not in skip and pid not in tree and pid not in detached and (pid in self.seen or self.match(pid, p)):
                detached.add(pid)
                detached |= descendants(procs, pid) - tree - skip  # a daemon's own helpers
        self.seen |= tree | detached
        total = sum(procs[pid].rss_kb for pid in tree)
        detached_rss = live = 0
        for pid in detached:
            p = procs[pid]
            total += p.rss_kb
            detached_rss += p.rss_kb
            live += 1
            if pid not in self.first_cpu:
                # A process that was already running when the window opened is charged
                # only for what it uses from then on.  Clamp a lower first sample
                # to zero; it may already belong to a newer process lifetime.
                base = self.baseline[pid].cpu_s if pid in self.baseline else 0.0
                self.first_cpu[pid] = max(p.cpu_s, base)
                self.last_cpu[pid] = max(0.0, p.cpu_s - base)
                self.detached_raw[pid] = p.cpu_s
            else:
                previous = self.detached_raw[pid]
                if p.cpu_s < previous:
                    # Preserve charges from the previous lifetime, then count
                    # the new lifetime from zero.
                    self.first_cpu[pid] = 0.0
                    self.last_cpu[pid] += p.cpu_s
                else:
                    self.last_cpu[pid] += p.cpu_s - previous
                self.detached_raw[pid] = p.cpu_s
        self.peak_rss_kb = max(self.peak_rss_kb, total)
        self.samples += 1
        self.history.append((now, self.detached_cpu_s(), live, detached_rss))

    def quiet_at(self, since: float, window: float = QUIET_WINDOW_S, fraction: float = QUIET_CPU_FRACTION) -> float | None:
        """Time of the first sample at or after `since` from which the detached processes
        were quiet: none left, or under `fraction` of a core over the next `window` seconds.
        None if that has not been seen yet."""
        obs = [h for h in self.history if h[0] >= since]
        for i, (t, cpu, live, _) in enumerate(obs):
            if live == 0:
                return t
            for t2, cpu2, _, _ in obs[i + 1:]:
                if t2 - t >= window:
                    if cpu2 - cpu <= fraction * (t2 - t):
                        return t
                    break
        return None


class Sampler:
    """Samples on a background thread between `start()` and `finish()`; `finish()` then keeps
    sampling on the caller's thread until the detached processes are quiet."""

    def __init__(self, match: Match | None = None, root: int | None = None, interval: float = INTERVAL_S,
                 snap: Callable[[], dict[int, Proc]] = snapshot, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep):
        self.interval = interval
        self.snap, self.clock, self.sleep = snap, clock, sleep
        self.match, self.root = match, root if root is not None else os.getpid()
        self.tracker: TreeTracker | None = None
        self.error: str | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _observe(self) -> None:
        now = self.clock()
        self.tracker.observe(self.snap(), now)

    def _run(self) -> None:
        while not self._stop.wait(self.interval):
            try:
                self._observe()
            except Exception as exc:  # noqa: BLE001
                self.error = str(exc)
                return

    def start(self) -> "Sampler":
        """Raises SamplerUnavailable if the process table can't be read."""
        self.tracker = TreeTracker(self.root, self.match, self.snap())
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join()
            self._thread = None

    def finish(self, quiet_timeout: float) -> dict | None:
        """Call when the measured commands have returned. Waits for the detached processes
        to go quiet (at most `quiet_timeout` seconds) and returns:

          peak_rss_kb      peak of the summed RSS of every tracked process
          detached_cpu_s   CPU time used by processes nobody waited for
          quiet_s          seconds from this call until they were quiet; None on timeout
          idle_rss_kb      their summed RSS once quiet (0 if none are left); None on timeout
          samples          how many samples the above rest on

        None if sampling failed part-way."""
        self.stop()
        returned = self.clock()
        try:
            if self.error:
                raise SamplerUnavailable(self.error)
            self.tracker.observe(self.snap(), returned)  # nothing left running reads as exactly 0
            while (quiet := self.tracker.quiet_at(returned)) is None and self.clock() - returned < quiet_timeout:
                self.sleep(self.interval)
                self._observe()
        except Exception as exc:  # noqa: BLE001
            self.error = str(exc)
            return None
        t = self.tracker
        return {
            "peak_rss_kb": t.peak_rss_kb,
            "detached_cpu_s": t.detached_cpu_s(),
            "quiet_s": None if quiet is None else max(0.0, quiet - returned),
            "idle_rss_kb": None if quiet is None else t.history[-1][3],
            "samples": t.samples,
        }


class PeakRss:
    """Peak summed RSS of this process's descendants plus detached vepo lease daemons
    working under `work`, sampled every 0.1 s. (`agent_e2e_bench.py`.)"""

    def __init__(self, work: Path):
        work = str(work)
        self.peak_kb = 0
        self._sampler = Sampler(match=lambda pid, p: "lease start" in p.cmd and work in p.cmd)

    def __enter__(self) -> "PeakRss":
        try:
            self._sampler.start()
        except SamplerUnavailable:
            pass
        return self

    def __exit__(self, *exc) -> None:
        self._sampler.stop()
        if self._sampler.tracker is not None:
            try:
                self._sampler._observe()
            except Exception:  # noqa: BLE001
                pass
            self.peak_kb = self._sampler.tracker.peak_rss_kb


# --------------------------------------------------------------------------- waited children


def maxrss_kb(ru) -> float:
    """`ru_maxrss` is bytes on macOS and kilobytes on Linux."""
    return ru.ru_maxrss / 1024 if sys.platform == "darwin" else float(ru.ru_maxrss)


class RusagePopen(subprocess.Popen):
    """A Popen that reaps its child with `os.wait4`, so the child's resource usage (CPU
    time, peak RSS; its waited-for descendants included) is in `.rusage` afterwards.
    `.rusage` stays None if the interpreter reaped the child some other way."""

    rusage = None

    def _try_wait(self, wait_flags):  # called by wait() and communicate() on POSIX
        try:
            pid, status, usage = os.wait4(self.pid, wait_flags)
        except ChildProcessError:
            return self.pid, 0
        if pid == self.pid:
            self.rusage = usage
        return pid, status


def run(argv, cwd=None, env=None, capture: bool = True) -> tuple[subprocess.CompletedProcess, object]:
    """`subprocess.run(argv, text=True, capture_output=capture)` plus the child's rusage
    (None if it could not be had)."""
    pipe = subprocess.PIPE if capture else None
    with RusagePopen(argv, cwd=cwd, env=env, text=True, stdout=pipe, stderr=pipe) as p:
        try:
            out, err = p.communicate()
        except BaseException:
            p.kill()
            raise
    return subprocess.CompletedProcess(argv, p.returncode, out, err), p.rusage
