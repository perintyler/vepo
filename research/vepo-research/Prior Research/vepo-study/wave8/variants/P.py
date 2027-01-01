CASES = [
    (
        "ancestor_walk_stops_after_parent",
        """        pid = procs[pid].ppid
    return out


Match =""",
        """        pid = procs[pid].ppid
        if len(out) == 2:
            break
    return out


Match =""",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_long_ancestry_cycle_keeps_only_the_ordinary_child(self):
        tracker = TreeTracker(100)
        tracker.observe({
            100: Proc(200, 10, 4, "root"),
            200: Proc(300, 20, 3, "parent"),
            300: Proc(100, 40, 2, "grandparent"),
            400: Proc(100, 5, 1, "child"),
        }, 0)
        self.assertEqual(tracker.peak_rss_kb, 5)
        self.assertEqual(tracker.detached_cpu_s(), 0)


if __name__ == "__main__":
    unittest.main()
""",
    ),
    (
        "seen_ancestor_bypasses_exclusion",
        """if pid not in skip and pid not in tree and pid not in detached and (pid in self.seen or self.match(pid, p)):""",
        """if pid not in tree and pid not in detached and (pid in self.seen or (pid not in skip and self.match(pid, p))):""",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_previous_child_that_becomes_an_ancestor_is_excluded(self):
        tracker = TreeTracker(100)
        tracker.observe({
            100: Proc(1, 100, 3, "root"),
            200: Proc(100, 10, 1, "child"),
        }, 0)
        tracker.observe({
            100: Proc(200, 100, 4, "root"),
            200: Proc(1, 80, 7, "now the parent"),
            300: Proc(100, 20, 2, "child"),
        }, 1)
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        self.assertEqual(tracker.history[-1][2:], (0, 0))


if __name__ == "__main__":
    unittest.main()
""",
    ),
    (
        "equal_counter_discards_baseline",
        "baseline and baseline.cpu_s <= p.cpu_s else 0.0",
        "baseline and baseline.cpu_s < p.cpu_s else 0.0",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_unchanged_preexisting_counter_costs_zero(self):
        daemon = Proc(1, 20, 8, "daemon")
        tracker = TreeTracker(100, match=lambda pid, proc: pid == 200, baseline={200: daemon})
        tracker.observe({200: daemon}, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)


if __name__ == "__main__":
    unittest.main()
""",
    ),
    (
        "reset_compares_with_lifetime_start",
        "elif p.cpu_s < self.last_cpu[pid]:",
        "elif p.cpu_s < self.first_cpu[pid]:",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_drop_above_baseline_still_starts_a_new_lifetime(self):
        tracker = TreeTracker(
            100,
            match=lambda pid, proc: pid == 200,
            baseline={200: Proc(1, 20, 2, "daemon")},
        )
        tracker.observe({200: Proc(1, 20, 7, "daemon")}, 0)
        tracker.observe({200: Proc(1, 20, 3, "daemon")}, 1)
        self.assertEqual([sample[1] for sample in tracker.history], [5, 8])


if __name__ == "__main__":
    unittest.main()
""",
    ),
    (
        "previous_daemon_stays_detached_under_root",
        "if pid not in skip and pid not in tree and pid not in detached and (pid in self.seen or self.match(pid, p)):",
        "if pid not in skip and (pid not in tree or pid in self.last_cpu) and pid not in detached and (pid in self.seen or self.match(pid, p)):",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_returning_to_root_preserves_only_existing_detached_charge(self):
        tracker = TreeTracker(100, match=lambda pid, proc: pid == 200)
        tracker.observe({
            100: Proc(1, 100, 3, "root"),
            200: Proc(1, 20, 2, "daemon"),
        }, 0)
        tracker.observe({
            100: Proc(1, 100, 4, "root"),
            200: Proc(100, 20, 4, "daemon"),
        }, 1)
        self.assertEqual(tracker.detached_cpu_s(), 2)
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.quiet_at(1), 1)


if __name__ == "__main__":
    unittest.main()
""",
    ),
    (
        "quiet_rejects_exact_cpu_limit",
        "if cpu2 - cpu <= fraction * (t2 - t):",
        "if cpu2 - cpu < fraction * (t2 - t):",
        """import unittest

from proc_sampler import Proc, TreeTracker


class TrackerTest(unittest.TestCase):
    def test_quiet_accepts_exact_cpu_limit_at_full_window(self):
        tracker = TreeTracker(100, match=lambda pid, proc: pid == 200)
        tracker.observe({200: Proc(1, 10, 0, "daemon")}, 0)
        tracker.observe({200: Proc(1, 10, 0.125, "daemon")}, 0.5)
        self.assertEqual(tracker.quiet_at(0, window=0.5, fraction=0.25), 0)


if __name__ == "__main__":
    unittest.main()
""",
    ),
]
