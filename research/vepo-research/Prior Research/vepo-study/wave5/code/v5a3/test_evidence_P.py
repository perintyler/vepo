import unittest

from proc_sampler import Proc, TreeTracker


class TreeTrackerTests(unittest.TestCase):
    def test_cycle_excludes_root_and_ancestors_but_keeps_children(self):
        tracker = TreeTracker(10, match=lambda pid, proc: True)
        tracker.observe(
            {
                10: Proc(20, 100, 10.0, "root"),
                20: Proc(10, 200, 20.0, "ancestor"),
                30: Proc(10, 3, 1.0, "child"),
            },
            now=0.0,
        )
        self.assertEqual(tracker.seen, {30})
        self.assertEqual(tracker.peak_rss_kb, 3)
        self.assertEqual(tracker.history[-1], (0.0, 0.0, 0, 0))

    def test_root_self_parent_and_child_reparenting(self):
        tracker = TreeTracker(10)
        tracker.observe(
            {
                10: Proc(10, 100, 10.0, "root"),
                30: Proc(10, 3, 1.0, "child"),
            },
            now=0.0,
        )
        self.assertEqual(tracker.seen, {30})
        self.assertEqual(tracker.peak_rss_kb, 3)

        tracker.observe(
            {
                10: Proc(1, 100, 10.0, "root"),
                30: Proc(1, 3, 1.25, "child"),
                40: Proc(30, 4, 0.25, "helper"),
            },
            now=0.25,
        )
        self.assertEqual(tracker.peak_rss_kb, 7)
        self.assertEqual(tracker.history[-1], (0.25, 1.5, 2, 7))

    def test_counter_drops_preserve_charges_and_restart_from_zero(self):
        tracker = TreeTracker(
            10, match=lambda pid, proc: True,
            baseline={
                20: Proc(1, 2, 5.0, "existing"),
                30: Proc(1, 3, 9.0, "reused"),
            },
        )
        tracker.observe(
            {
                20: Proc(1, 2, 6.0, "existing"),
                30: Proc(1, 3, 0.5, "reused"),
            },
            now=0.0,
        )
        tracker.observe(
            {20: Proc(1, 2, 0.25, "replacement")},
            now=0.25,
        )
        tracker.observe(
            {20: Proc(1, 2, 0.75, "replacement")},
            now=0.5,
        )
        tracker.observe(
            {20: Proc(1, 2, 0.75, "replacement")},
            now=1.0,
        )

        self.assertEqual([sample[1] for sample in tracker.history], [1.5, 1.75, 2.25, 2.25])
        self.assertEqual(tracker.detached_cpu_s(), 2.25)
        self.assertEqual(tracker.quiet_at(since=0.0), 0.5)


if __name__ == "__main__":
    unittest.main()
