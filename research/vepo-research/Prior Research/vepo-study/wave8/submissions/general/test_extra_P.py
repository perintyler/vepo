import unittest

from proc_sampler import Proc, TreeTracker


class ProcessTreeRegressionTests(unittest.TestCase):
    def test_cycle_does_not_admit_an_ancestors_other_children(self):
        tracker = TreeTracker(10, match=lambda pid, proc: pid in {10, 20, 30})
        tracker.observe({
            10: Proc(20, 1000, 5, "root"),
            20: Proc(30, 2000, 6, "parent"),
            30: Proc(10, 3000, 7, "ancestor in cycle"),
            31: Proc(30, 4000, 8, "ancestor's other child"),
            11: Proc(10, 11, 9, "child"),
            12: Proc(11, 12, 10, "grandchild"),
        }, 0)
        self.assertEqual(tracker.peak_rss_kb, 23)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        self.assertEqual(tracker.quiet_at(0), 0)

        tracker.observe({
            10: Proc(10, 1000, 6, "root during a self-cycle"),
            11: Proc(10, 24, 10, "child"),
            12: Proc(11, 12, 11, "grandchild"),
        }, 1)
        self.assertEqual(tracker.peak_rss_kb, 36)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        self.assertEqual(tracker.quiet_at(1), 1)

    def test_independent_resets_survive_absence_and_second_detachment(self):
        tracker = TreeTracker(10, baseline={
            11: Proc(1, 2, 8, "old child"),
            12: Proc(1, 4, 10, "old helper"),
        })
        root = {10: Proc(1, 1000, 20, "root")}
        tracker.observe(root | {
            11: Proc(10, 2, 9, "child"),
            12: Proc(11, 4, 12, "helper"),
        }, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        tracker.observe(root | {
            11: Proc(1, 5, 11, "detached child"),
            12: Proc(11, 7, 2, "helper with reset counter"),
        }, 1)
        self.assertEqual(tracker.detached_cpu_s(), 5)
        self.assertEqual(tracker.peak_rss_kb, 12)
        tracker.observe(root, 2)
        self.assertEqual(tracker.detached_cpu_s(), 5)
        self.assertEqual(tracker.quiet_at(2), 2)
        tracker.observe(root | {
            11: Proc(10, 3, 1, "back below root"),
            12: Proc(1, 4, 0, "detached helper with reset counter"),
        }, 3)
        self.assertEqual(tracker.detached_cpu_s(), 5)
        tracker.observe(root | {
            11: Proc(1, 5, 2, "detached child with reset counter"),
            12: Proc(1, 7, 1, "detached helper"),
        }, 4)
        self.assertEqual(tracker.detached_cpu_s(), 8)
        self.assertIsNone(tracker.quiet_at(3))
        tracker.observe(root | {
            11: Proc(1, 5, 2, "quiet child"),
            12: Proc(1, 7, 1, "quiet helper"),
        }, 5)
        self.assertEqual(tracker.quiet_at(3), 4)
