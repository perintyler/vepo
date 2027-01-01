import unittest
from proc_sampler import Proc, TreeTracker

class TreeTrackerIssueTests(unittest.TestCase):
    def test_root_and_ancestors_excluded_under_cycles(self):
        procs = {
            1: Proc(2, 10, 1.0, "ancestor"),
            2: Proc(1, 20, 2.0, "root"),
            3: Proc(2, 30, 3.0, "child"),
            4: Proc(4, 40, 4.0, "root-self-parent"),
        }
        tracker = TreeTracker(2)
        tracker.observe(procs, 0.0)
        self.assertEqual(tracker.peak_rss_kb, 30)
        self.assertNotIn(1, tracker.seen)
        self.assertNotIn(2, tracker.seen)
        self.assertIn(3, tracker.seen)

    def test_detached_cpu_does_not_decrease_on_counter_reset(self):
        tracker = TreeTracker(1, match=lambda pid, proc: pid == 9)
        tracker.observe({9: Proc(80, 5, 10.0, "detached")}, 0.0)
        self.assertEqual(tracker.detached_cpu_s(), 10.0)
        tracker.observe({9: Proc(80, 5, 3.0, "detached")}, 1.0)
        self.assertEqual(tracker.detached_cpu_s(), 13.0)
        tracker.observe({9: Proc(80, 5, 4.0, "detached")}, 2.0)
        self.assertEqual(tracker.detached_cpu_s(), 14.0)

    def test_first_detached_observation_below_baseline_starts_at_zero(self):
        tracker = TreeTracker(1, match=lambda pid, proc: pid == 9,
                              baseline={9: Proc(80, 5, 12.0, "old")})
        tracker.observe({9: Proc(80, 5, 2.0, "new")}, 0.0)
        self.assertEqual(tracker.detached_cpu_s(), 2.0)
        tracker.observe({9: Proc(80, 5, 3.0, "new")}, 1.0)
        self.assertEqual(tracker.detached_cpu_s(), 3.0)

    def test_ordinary_pre_window_baseline_is_subtracted(self):
        tracker = TreeTracker(1, match=lambda pid, proc: pid == 9,
                              baseline={9: Proc(80, 5, 5.0, "old")})
        tracker.observe({9: Proc(80, 5, 7.0, "new")}, 0.0)
        self.assertEqual(tracker.detached_cpu_s(), 2.0)
