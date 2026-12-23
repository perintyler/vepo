"""Check attribution on successive snapshots and time a development workload."""
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from proc_sampler import Proc, TreeTracker

tracker = TreeTracker(10, lambda pid, proc: proc.cmd == "daemon")
tracker.observe({10: Proc(1, 100, 0, "root"), 11: Proc(10, 50, 0.5, "child"),
                 20: Proc(1, 30, 1.0, "daemon"), 21: Proc(20, 20, 0.5, "helper")}, 1.0)
tracker.observe({10: Proc(1, 100, 0, "root"), 11: Proc(1, 50, 0.75, "child")}, 2.0)
assert tracker.seen == {11, 20, 21}
assert tracker.peak_rss_kb == 100
assert tracker.history == [(1.0, 1.5, 2, 50), (2.0, 2.25, 1, 50)]
assert tracker.quiet_at(1.0) is None

procs = {10: Proc(1, 100, 0, "root")}
for offset in range(500):
    daemon = 100 + 3 * offset
    procs[daemon] = Proc(1, 30, 1.0, "daemon")
    procs[daemon + 1] = Proc(daemon, 5, 0.25, "helper")
    procs[daemon + 2] = Proc(1, 5, 0.25, "unrelated")
times = []
for _ in range(5):
    tracker = TreeTracker(10, lambda pid, proc: proc.cmd == "daemon")
    start = perf_counter()
    tracker.observe(procs, 1.0)
    times.append((perf_counter() - start) * 1000)
print(f"Development workload median: {median(times):.2f} ms")
