import unittest

from proc_sampler import Proc, TreeTracker


class TreeTrackerBoundaryTests(unittest.TestCase):
    def test_previously_tracked_process_is_excluded_when_it_becomes_an_ancestor(self):
        tracker = TreeTracker(10, match=lambda pid, proc: pid == 20)
        tracker.observe({
            10: Proc(1, 1000, 100, "root"),
            20: Proc(1, 30, 2, "daemon"),
        }, 0)
        self.assertEqual(tracker.detached_cpu_s(), 2)
        self.assertEqual(tracker.peak_rss_kb, 30)

        tracker.observe({
            10: Proc(20, 1000, 101, "root"),
            20: Proc(30, 2000, 20, "daemon"),
            30: Proc(10, 3000, 30, "ancestor"),
            40: Proc(30, 4000, 40, "other child of ancestor"),
            50: Proc(10, 19, 1, "ordinary child"),
            60: Proc(50, 23, 2, "ordinary grandchild"),
        }, 1)
        self.assertEqual(tracker.detached_cpu_s(), 2)
        self.assertEqual(tracker.peak_rss_kb, 42)
        self.assertEqual(tracker.quiet_at(1), 1)

        tracker.observe({
            10: Proc(1, 1000, 102, "root"),
            50: Proc(1, 27, 3, "ordinary child"),
            60: Proc(50, 24, 3, "ordinary grandchild"),
        }, 2)
        self.assertEqual(tracker.detached_cpu_s(), 8)
        self.assertEqual(tracker.peak_rss_kb, 51)
        self.assertIsNone(tracker.quiet_at(2))

    def test_reset_counts_as_work_when_deciding_whether_daemon_is_quiet(self):
        tracker = TreeTracker(
            10,
            match=lambda pid, proc: pid == 20,
            baseline={20: Proc(1, 50, 20, "daemon")},
        )
        for now, counter, charged in ((0, 21, 1), (1, 22, 2), (2, 0.5, 2.5), (3, 0.5, 2.5)):
            with self.subTest(now=now):
                tracker.observe({20: Proc(1, 50, counter, "daemon")}, now)
                self.assertEqual(tracker.detached_cpu_s(), charged)
                expected_quiet = 2 if now == 3 else None
                self.assertEqual(tracker.quiet_at(1, window=1, fraction=0.25), expected_quiet)

    def test_drop_on_first_detached_sample_compares_against_pre_window_baseline(self):
        tracker = TreeTracker(10, baseline={
            20: Proc(10, 50, 8, "child"),
            30: Proc(10, 50, 8, "child"),
        })
        tracker.observe({
            20: Proc(10, 50, 9, "child"),
            30: Proc(10, 50, 9, "child"),
        }, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        tracker.observe({
            20: Proc(1, 50, 0.25, "child"),
            30: Proc(1, 50, 8, "child"),
        }, 1)
        self.assertEqual(tracker.detached_cpu_s(), 0.25)
        tracker.observe({
            20: Proc(1, 50, 0.75, "child"),
            30: Proc(1, 50, 8.5, "child"),
        }, 2)
        self.assertEqual(tracker.detached_cpu_s(), 1.25)
