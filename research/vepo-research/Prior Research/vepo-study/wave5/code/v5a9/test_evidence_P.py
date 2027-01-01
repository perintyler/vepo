import unittest

from proc_sampler import Proc, TreeTracker


def proc(parent, cpu=0, rss=10):
    return Proc(parent, rss, cpu, "")


class TreeTrackerTests(unittest.TestCase):
    def test_cycles_exclude_root_and_ancestors(self):
        tracker = TreeTracker(1, match=lambda pid, process: pid in (1, 2))
        tracker.observe({1: proc(2, 100, 100), 2: proc(1, 100, 100), 3: proc(1), 4: proc(3)}, 0)
        self.assertEqual(tracker.seen, {3, 4})
        self.assertEqual(tracker.peak_rss_kb, 20)
        tracker.observe({1: proc(1, 100, 100), 3: proc(1), 4: proc(3)}, 1)
        self.assertEqual(tracker.seen, {3, 4})
        self.assertEqual(tracker.peak_rss_kb, 20)
        self.assertEqual(tracker.detached_cpu_s(), 0)

    def test_detached_charges_survive_counter_drops(self):
        tracker = TreeTracker(1, baseline={2: proc(1, 10), 3: proc(1, 10)})
        tracker.observe({1: proc(0), 2: proc(1, 11), 3: proc(1, 11)}, 0)
        tracker.observe({1: proc(0), 2: proc(0, 12), 3: proc(0, 1)}, 1)
        tracker.observe({1: proc(0), 3: proc(0, 2)}, 2)
        tracker.observe({1: proc(0), 2: proc(0, 1), 3: proc(0, 2)}, 3)
        tracker.observe({1: proc(0), 2: proc(0, 0), 3: proc(0, 2)}, 4)
        tracker.observe({1: proc(0), 2: proc(0, 2), 3: proc(0, 3)}, 5)
        self.assertEqual([sample[1] for sample in tracker.history], [0, 3, 4, 5, 5, 8])
