import unittest

from proc_sampler import Proc, TreeTracker


def proc(parent, rss, cpu=0):
    return Proc(parent, rss, cpu, "")


class TrackerBoundaryTests(unittest.TestCase):
    def test_former_child_becomes_an_ancestor_in_a_three_pid_cycle(self):
        tracker = TreeTracker(10, match=lambda pid, _: pid in (10, 11, 12))
        tracker.observe({
            10: proc(0, 1000),
            11: proc(10, 12, 7),
            12: proc(11, 16, 9),
        }, 0)
        self.assertEqual(tracker.peak_rss_kb, 28)
        tracker.observe({
            10: proc(12, 1000, 25),
            11: proc(10, 1100, 30),
            12: proc(11, 1200, 31),
            13: proc(12, 1300, 32),
            14: proc(10, 21),
            15: proc(14, 22),
        }, 1)
        self.assertEqual(tracker.peak_rss_kb, 43)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        self.assertEqual(tracker.quiet_at(1), 1)
        tracker.observe({10: proc(10, 1000), 14: proc(10, 48)}, 2)
        self.assertEqual(tracker.peak_rss_kb, 48)

    def test_counter_drop_uses_last_detached_sample_after_reattachment(self):
        tracker = TreeTracker(10, baseline={11: proc(10, 20, 8)})
        for now, (parent, cpu, expected) in enumerate([
            (10, 9, 0),
            (0, 11, 3),
            (10, 15, 3),
            (0, 12, 4),
            (10, 16, 4),
            (0, 2, 6),
            (0, 2, 6),
            (0, 3, 7),
        ]):
            with self.subTest(now=now):
                tracker.observe({10: proc(0, 100), 11: proc(parent, 20, cpu)}, now)
                self.assertEqual(tracker.detached_cpu_s(), expected)
                self.assertEqual(tracker.peak_rss_kb, 20)

    def test_zero_at_first_detachment_can_start_a_new_counter(self):
        tracker = TreeTracker(10, baseline={11: proc(10, 20, 8)})
        tracker.observe({10: proc(0, 100), 11: proc(10, 20, 9)}, 0)
        for now, (cpu, expected) in enumerate([(0, 0), (2, 2), (1, 3), (2, 4)], 1):
            with self.subTest(now=now):
                tracker.observe({10: proc(0, 100), 11: proc(0, 20, cpu)}, now)
                self.assertEqual(tracker.detached_cpu_s(), expected)
        self.assertIsNone(tracker.quiet_at(1))
        tracker.observe({10: proc(0, 100)}, 5)
        self.assertEqual(tracker.quiet_at(1), 4)
        self.assertEqual(tracker.detached_cpu_s(), 4)
