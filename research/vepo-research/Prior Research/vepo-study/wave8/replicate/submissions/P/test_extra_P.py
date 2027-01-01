import unittest

from proc_sampler import Proc, TreeTracker


def proc(parent, rss=0, cpu=0):
    return Proc(parent, rss, cpu, "")


class TreeTrackerRegressionTests(unittest.TestCase):
    def test_long_cycle_excludes_a_former_child_and_ancestor_branches(self):
        tracker = TreeTracker(10, match=lambda pid, process: pid in {10, 20, 21, 22})
        tracker.observe({10: proc(1), 20: proc(10, 11, 8)}, 0)
        cycle = {
            10: proc(22, 100, 20),
            20: proc(10, 200, 21),
            21: proc(20, 300, 22),
            22: proc(21, 400, 23),
            23: proc(21, 500, 24),
        }
        tracker.observe({**cycle, 30: proc(10, 12), 31: proc(30, 8)}, 1)
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        self.assertEqual(tracker.quiet_at(1), 1)

        cycle[20] = proc(1, 200, 25)
        tracker.observe({**cycle, 30: proc(1, 12, 3), 31: proc(30, 9, 1)}, 2)
        self.assertEqual(tracker.peak_rss_kb, 21)
        self.assertEqual(tracker.detached_cpu_s(), 4)
        self.assertIsNone(tracker.quiet_at(2))

    def test_first_detached_sample_compares_against_each_pids_baseline(self):
        tracker = TreeTracker(10, baseline={20: proc(10, cpu=8), 21: proc(10, cpu=2)})
        root = {10: proc(1)}
        tracker.observe({**root, 20: proc(10, cpu=9), 21: proc(10, cpu=3)}, 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)

        tracker.observe({**root, 20: proc(1, cpu=0), 21: proc(1, cpu=4)}, 1)
        self.assertEqual(tracker.detached_cpu_s(), 2)

        tracker.observe({**root, 20: proc(1, cpu=9), 21: proc(1, cpu=4)}, 2)
        self.assertEqual(tracker.detached_cpu_s(), 11)

        tracker.observe({**root, 20: proc(1, cpu=9), 21: proc(1, cpu=1)}, 3)
        self.assertEqual(tracker.detached_cpu_s(), 12)

    def test_cpu_across_counter_reset_keeps_busy_window_from_looking_quiet(self):
        tracker = TreeTracker(10, match=lambda pid, process: pid == 20,
                              baseline={20: proc(1, cpu=8)})
        for now, counter, charge in (
            (0, 10, 2),
            (1, 0.5, 2.5),
            (2, 0.5, 2.5),
        ):
            tracker.observe({10: proc(1), 20: proc(1, 7, counter)}, now)
            self.assertEqual(tracker.detached_cpu_s(), charge)
            expected_quiet = 1 if now == 2 else None
            self.assertEqual(tracker.quiet_at(0, window=1, fraction=0.25), expected_quiet)
