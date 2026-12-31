#!/usr/bin/env python3
"""Tests for proc_sampler.py. Run: python3 scripts/test_proc_sampler.py"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proc_sampler as ps  # noqa: E402
from proc_sampler import Proc  # noqa: E402

ROOT = 100


def table(**procs: tuple) -> dict[int, Proc]:
    """table(p200=(ppid, rss_kb, cpu_s, cmd), ...) plus init and the root."""
    out = {1: Proc(0, 10, 0.0, "init"), 50: Proc(1, 10, 0.0, "shell"), ROOT: Proc(50, 500, 9.0, "harness")}
    for name, (ppid, rss, cpu, cmd) in procs.items():
        out[int(name[1:])] = Proc(ppid, rss, cpu, cmd)
    return out


class ParseTest(unittest.TestCase):
    def test_cpu_time_formats(self):
        self.assertAlmostEqual(ps.parse_cpu("0:00.03"), 0.03)
        self.assertAlmostEqual(ps.parse_cpu("2:07.36"), 127.36)
        self.assertAlmostEqual(ps.parse_cpu("01:02:03"), 3723)
        self.assertAlmostEqual(ps.parse_cpu("2-01:02:03"), 2 * 86400 + 3723)

    def test_ps_output(self):
        out = (
            "    1     0   9296   2:07.36 /sbin/launchd\n"
            "  321     1  11456   0:44.99 /usr/libexec/logd --flag value\n"
            "  400   321     12   0:00.00 ps -ax -o pid= -o ppid= -o rss= -o time= -o args=\n"
            "  401   321      0   0:00.00\n"
            "garbage line\n"
        )
        procs = ps.parse_ps(out)
        self.assertEqual(procs[321], Proc(1, 11456, 44.99, "/usr/libexec/logd --flag value"))
        self.assertEqual(procs[401].cmd, "")
        self.assertNotIn(400, procs, "the sample must not count itself")
        self.assertEqual(set(procs), {1, 321, 401})

    def test_procfs_stat_with_spaces_and_parentheses_in_the_name(self):
        stat = "4242 (tmux: server (1)) S 77 4242 4242 0 -1 4194560 100 0 0 0 150 50 0 0 20 0 1 0 12345 1000000 256 " + "0 " * 30
        ppid, rss_kb, cpu_s, comm = ps.parse_proc_stat(stat, ticks=100, page_kb=4)
        self.assertEqual((ppid, rss_kb, comm), (77, 1024, "tmux: server (1)"))
        self.assertAlmostEqual(cpu_s, 2.0)

    def test_tree_walks(self):
        procs = table(p200=(ROOT, 1, 0, "a"), p201=(200, 1, 0, "b"), p300=(1, 1, 0, "c"))
        self.assertEqual(ps.descendants(procs, ROOT), {200, 201})
        self.assertEqual(ps.ancestors(procs, ROOT), {ROOT, 50, 1})


class TrackerTest(unittest.TestCase):
    def test_peak_is_the_sum_over_the_tree_and_matched_daemons(self):
        t = ps.TreeTracker(ROOT, match=lambda pid, p: "daemon" in p.cmd)
        t.observe(table(p200=(ROOT, 1000, 0.1, "tool"), p201=(200, 500, 0.1, "helper"),
                        p300=(1, 2000, 0.0, "tool daemon"), p301=(1, 9999, 5.0, "someone else")), 0.0)
        self.assertEqual(t.peak_rss_kb, 3500)  # not the harness, not its ancestors, not strangers
        t.observe(table(p300=(1, 2500, 0.0, "tool daemon")), 0.1)
        self.assertEqual(t.peak_rss_kb, 3500)

    def test_a_child_that_detaches_is_followed_and_charged_from_zero(self):
        t = ps.TreeTracker(ROOT)
        t.observe(table(p200=(ROOT, 100, 0.02, "tool --detach")), 0.0)
        self.assertEqual(t.detached_cpu_s(), 0.0)  # still a child: the caller waits for it
        t.observe(table(p200=(1, 100, 0.50, "tool --detach")), 0.1)  # re-parented
        self.assertAlmostEqual(t.detached_cpu_s(), 0.50)
        t.observe(table(), 0.2)  # gone: what it used still counts
        self.assertAlmostEqual(t.detached_cpu_s(), 0.50)
        self.assertEqual(t.history[-1][2:], (0, 0))

    def test_children_of_a_detached_process_are_followed(self):
        t = ps.TreeTracker(ROOT, match=lambda pid, p: "daemon" in p.cmd)
        t.observe(table(p300=(1, 100, 0.0, "tool daemon"), p301=(300, 50, 0.2, "watchdog"), p302=(301, 25, 0.1, "helper")), 0.0)
        self.assertEqual(t.peak_rss_kb, 175)
        self.assertAlmostEqual(t.detached_cpu_s(), 0.3)
        t.observe(table(p302=(1, 25, 0.4, "helper")), 0.1)  # outlives its parents: still followed
        self.assertAlmostEqual(t.detached_cpu_s(), 0.6)
        self.assertEqual(t.history[-1][2:], (1, 25))

    def test_a_daemon_that_was_already_running_is_charged_only_for_the_window(self):
        before = table(p300=(1, 100, 40.0, "tool daemon"))
        t = ps.TreeTracker(ROOT, match=lambda pid, p: "daemon" in p.cmd, baseline=before)
        t.observe(table(p300=(1, 100, 40.25, "tool daemon")), 0.0)
        self.assertAlmostEqual(t.detached_cpu_s(), 0.25)

    def test_quiet_when_nothing_is_left(self):
        t = ps.TreeTracker(ROOT)
        t.observe(table(), 5.0)
        self.assertEqual(t.quiet_at(5.0), 5.0)

    def test_quiet_is_the_start_of_the_first_idle_window(self):
        t = ps.TreeTracker(ROOT, match=lambda pid, p: "daemon" in p.cmd)
        cpu = [0.0, 0.1, 0.2, 0.3, 0.30, 0.30, 0.30, 0.31, 0.31, 0.31]  # busy for 0.3 s, then idle
        for i, c in enumerate(cpu):
            t.observe(table(p300=(1, 700, c, "tool daemon")), i * 0.1)
            if i < 8:
                self.assertIsNone(t.quiet_at(0.0), f"sample {i}: an idle window has not been seen yet")
        self.assertAlmostEqual(t.quiet_at(0.0), 0.3)
        self.assertEqual(t.history[-1][3], 700)  # its memory once idle

    def test_never_quiet_while_the_daemon_keeps_working(self):
        t = ps.TreeTracker(ROOT, match=lambda pid, p: "daemon" in p.cmd)
        for i in range(30):
            t.observe(table(p300=(1, 700, i * 0.1, "tool daemon")), i * 0.1)
        self.assertIsNone(t.quiet_at(0.0))


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


class SamplerTest(unittest.TestCase):
    def sampler(self, snapshots):
        clock = FakeClock()
        it = iter(snapshots)
        last = [table()]

        def snap():
            last[0] = next(it, last[0])
            return last[0]

        s = ps.Sampler(match=lambda pid, p: "daemon" in p.cmd, root=ROOT, snap=snap, clock=clock, sleep=clock.sleep)
        s.tracker = ps.TreeTracker(ROOT, s.match, snap())  # start() without the thread
        return s

    def test_finish_waits_for_quiet_and_reports_idle_memory(self):
        busy = [table(p300=(1, 900, c, "tool daemon")) for c in (0.1, 0.2, 0.3)]
        idle = [table(p300=(1, 400, 0.3, "tool daemon"))] * 10
        out = self.sampler([table(), *busy, *idle]).finish(quiet_timeout=30)
        self.assertAlmostEqual(out["quiet_s"], 0.2)  # the sample from which it used nothing more
        self.assertEqual(out["idle_rss_kb"], 400)
        self.assertEqual(out["peak_rss_kb"], 900)
        self.assertAlmostEqual(out["detached_cpu_s"], 0.3)

    def test_nothing_left_running_is_quiet_at_once(self):
        out = self.sampler([table(), table()]).finish(quiet_timeout=30)
        self.assertEqual((out["quiet_s"], out["idle_rss_kb"], out["detached_cpu_s"]), (0.0, 0, 0.0))

    def test_timeout_reports_unknown_not_zero(self):
        forever = [table(p300=(1, 900, i * 0.1, "tool daemon")) for i in range(1000)]
        out = self.sampler([table(), *forever]).finish(quiet_timeout=2)
        self.assertIsNone(out["quiet_s"])
        self.assertIsNone(out["idle_rss_kb"])
        self.assertGreater(out["detached_cpu_s"], 1.5)

    def test_a_failing_process_table_gives_no_result(self):
        def broken():
            raise ps.SamplerUnavailable("no ps")

        s = self.sampler([table()])
        s.snap = broken
        self.assertIsNone(s.finish(quiet_timeout=1))
        self.assertIn("no ps", s.error)


# Busy until it has *used* one second of CPU, then idle. The loop is bounded by CPU time, not by
# the wall clock: on a loaded machine a one-second wall-clock loop gets only a fraction of a
# core (0.12-0.26 s measured at 4x oversubscription), and the sampler then correctly reports
# less CPU than the test demands. Bounded by CPU time, load only makes the busy phase longer.
BUSY_THEN_IDLE = "import time\nwhile time.process_time() < 1.0: pass\ntime.sleep(60)  # {token}"


class LiveTest(unittest.TestCase):
    """Against the real process table of this machine."""

    def test_snapshot_sees_this_process(self):
        procs = ps.snapshot()
        me = procs[os.getpid()]
        self.assertEqual(me.ppid, os.getppid())
        self.assertGreater(me.rss_kb, 1000)
        self.assertGreater(len(procs), 3)

    def test_run_reports_what_the_child_used(self):
        done, ru = ps.run([sys.executable, "-c", "x = bytearray(60 << 20)\nfor i in range(3_000_000): pass\nprint('ok')"])
        self.assertEqual((done.returncode, done.stdout), (0, "ok\n"))
        self.assertIsNotNone(ru, "this interpreter did not reap the child through wait4")
        self.assertGreater(ru.ru_utime + ru.ru_stime, 0.01)
        self.assertGreater(ps.maxrss_kb(ru), 50 * 1024)
        done, ru = ps.run([sys.executable, "-c", "import sys; sys.exit(3)"], capture=False)
        self.assertEqual(done.returncode, 3)

    def test_a_detached_process_is_charged_and_waited_for(self):
        token = f"proc-sampler-test-{os.getpid()}"
        code = BUSY_THEN_IDLE.format(token=token)
        launcher = ("import subprocess, sys\n"
                    "subprocess.Popen([sys.executable, '-c', sys.argv[1]], start_new_session=True,"
                    " stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)")
        sampler = ps.Sampler(match=lambda pid, p: token in p.cmd).start()
        try:
            subprocess.run([sys.executable, "-c", launcher, code], check=True)  # returns at once
            out = sampler.finish(quiet_timeout=20)
        finally:
            sampler.stop()
            for pid, p in ps.snapshot().items():
                if token in p.cmd and pid != os.getpid():
                    os.kill(pid, signal.SIGKILL)
        self.assertIsNotNone(out, sampler.error)
        self.assertIsNotNone(out["quiet_s"], "the process idles after one CPU-second; it must be seen to go quiet")
        self.assertGreater(out["quiet_s"], 0.3)
        self.assertGreater(out["detached_cpu_s"], 0.3)
        self.assertGreater(out["idle_rss_kb"], 1000)
        self.assertGreaterEqual(out["peak_rss_kb"], out["idle_rss_kb"])

    def test_peak_rss_context_manager(self):
        with tempfile.TemporaryDirectory() as tmp, ps.PeakRss(Path(tmp)) as mem:
            subprocess.run([sys.executable, "-c", "import time\nx = bytearray(80 << 20)\ntime.sleep(0.6)"], check=True)
        self.assertGreater(mem.peak_kb, 60 * 1024)


def proc(parent, cpu=0, rss=10):
    return Proc(parent, rss, cpu, "")


class TreeTrackerTests(unittest.TestCase):
    def test_previous_child_becomes_an_ancestor(self):
        tracker = ps.TreeTracker(1)
        tracker.observe({1: proc(0), 2: proc(1, 1)}, 0)
        tracker.observe({1: proc(2), 2: proc(0, 7, 80), 3: proc(1, 2, 20)}, 1)
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_daemon_returns_to_tree_after_unchanged_first_sample(self):
        daemon = proc(0, 8)
        tracker = ps.TreeTracker(1, match=lambda pid, p: pid == 2, baseline={2: daemon})
        tracker.observe({1: proc(0), 2: daemon}, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        tracker.observe({1: proc(0), 2: proc(0, 10)}, 1)
        tracker.observe({1: proc(0), 2: proc(1, 14)}, 2)
        self.assertEqual(tracker.detached_cpu_s(), 2)
        self.assertEqual(tracker.quiet_at(2), 2)

    def test_exact_cpu_limit_is_quiet(self):
        tracker = ps.TreeTracker(1, match=lambda pid, p: pid == 2)
        tracker.observe({2: proc(0, 0)}, 0)
        tracker.observe({2: proc(0, 0.125)}, 0.5)
        self.assertEqual(tracker.quiet_at(0, window=0.5, fraction=0.25), 0)

    def test_cycles_exclude_root_and_ancestors(self):
        tracker = ps.TreeTracker(1, match=lambda pid, process: pid in (1, 2))
        tracker.observe({1: proc(2, 100, 100), 2: proc(1, 100, 100), 3: proc(1), 4: proc(3)}, 0)
        self.assertEqual(tracker.seen, {3, 4})
        self.assertEqual(tracker.peak_rss_kb, 20)
        tracker.observe({1: proc(1, 100, 100), 3: proc(1), 4: proc(3)}, 1)
        self.assertEqual(tracker.seen, {3, 4})
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_cycle_cannot_claim_an_ancestors_other_children(self):
        tracker = ps.TreeTracker(1)
        tracker.observe({1: proc(2), 2: proc(1), 3: proc(1), 4: proc(2)}, 0)
        self.assertEqual(tracker.seen, {3})
        tracker.observe({1: proc(2), 2: proc(0), 3: proc(1), 4: proc(2, 30)}, 1)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_detached_charges_survive_counter_drops(self):
        tracker = ps.TreeTracker(1, baseline={2: proc(1, 10), 3: proc(1, 10)})
        tracker.observe({1: proc(0), 2: proc(1, 11), 3: proc(1, 11)}, 0)
        tracker.observe({1: proc(0), 2: proc(0, 12), 3: proc(0, 1)}, 1)
        tracker.observe({1: proc(0), 3: proc(0, 2)}, 2)
        tracker.observe({1: proc(0), 2: proc(0, 1), 3: proc(0, 2)}, 3)
        tracker.observe({1: proc(0), 2: proc(0, 0), 3: proc(0, 2)}, 4)
        tracker.observe({1: proc(0), 2: proc(0, 2), 3: proc(0, 3)}, 5)
        self.assertEqual([sample[1] for sample in tracker.history], [0, 3, 4, 5, 5, 8])


if __name__ == "__main__":
    unittest.main()
