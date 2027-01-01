import unittest

from proc_sampler import Proc, TreeTracker


class TreeTrackerBoundaryTests(unittest.TestCase):
    def test_previously_detached_process_becomes_an_ancestor_during_cycle(self):
        tracker = TreeTracker(10, match=lambda pid, proc: pid in {10, 20, 30})
        tracker.observe(
            {10: Proc(0, 400, 80, "root"), 20: Proc(0, 40, 2, "daemon")}, 0
        )
        tracker.observe(
            {
                10: Proc(20, 400, 81, "root"),
                20: Proc(30, 40, 60, "daemon"),
                30: Proc(10, 800, 99, "ancestor"),
                40: Proc(20, 900, 70, "ancestor's other child"),
                50: Proc(10, 60, 7, "ordinary child"),
                60: Proc(50, 15, 3, "grandchild"),
            },
            1,
        )

        self.assertEqual(tracker.peak_rss_kb, 75)
        self.assertEqual(tracker.history[-1], (1, 2, 0, 0))

        tracker.observe(
            {
                10: Proc(10, 400, 82, "root"),
                50: Proc(0, 60, 8, "reparented child"),
                60: Proc(50, 15, 4, "grandchild"),
            },
            2,
        )
        self.assertEqual(tracker.history[-1], (2, 14, 2, 75))
        self.assertEqual(tracker.peak_rss_kb, 75)

    def test_first_detached_sample_at_baseline_and_below_baseline(self):
        tracker = TreeTracker(
            10,
            match=lambda pid, proc: True,
            baseline={20: Proc(0, 10, 16, "daemon"), 30: Proc(0, 20, 32, "helper")},
        )
        tracker.observe(
            {20: Proc(0, 10, 16, "daemon"), 30: Proc(0, 20, 0, "helper")}, 0
        )
        self.assertEqual(tracker.history[-1], (0, 0, 2, 30))
        tracker.observe(
            {20: Proc(0, 10, 17, "daemon"), 30: Proc(0, 20, 2, "helper")}, 1
        )
        self.assertEqual(tracker.history[-1], (1, 3, 2, 30))

    def test_reset_after_returning_to_tree_does_not_hide_busy_window(self):
        tracker = TreeTracker(10, match=lambda pid, proc: pid == 20)
        root = Proc(0, 400, 0, "root")
        tracker.observe(
            {10: root, 20: Proc(0, 10, 64, "helper"), 30: Proc(20, 5, 1, "worker")}, 0
        )
        tracker.observe(
            {10: root, 20: Proc(10, 10, 65, "helper"), 30: Proc(0, 5, 1.25, "worker")},
            0.25,
        )
        tracker.observe(
            {10: root, 20: Proc(0, 10, 2, "helper"), 30: Proc(0, 5, 1.5, "worker")},
            0.5,
        )
        self.assertEqual([sample[1] for sample in tracker.history], [65, 65.25, 67.5])
        self.assertIsNone(tracker.quiet_at(0))
        tracker.observe(
            {10: root, 20: Proc(0, 10, 2, "helper"), 30: Proc(0, 5, 1.5, "worker")},
            1,
        )
        self.assertEqual(tracker.quiet_at(0), 0.5)
