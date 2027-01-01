"""Deterministic TreeTracker regression tests."""

import unittest

from proc_sampler import Proc, TreeTracker


class TreeTrackerEvidenceTest(unittest.TestCase):
    def test_transient_cycle_excludes_root_and_ancestors_but_keeps_children(self):
        tracker = TreeTracker(100, match=lambda pid, proc: pid in {50, 60, 100})
        tracker.observe(
            {
                100: Proc(50, 500, 9.0, "root"),
                50: Proc(60, 400, 7.0, "ancestor"),
                60: Proc(100, 300, 6.0, "ancestor"),
                200: Proc(100, 30, 2.0, "child"),
                201: Proc(200, 10, 1.0, "grandchild"),
            },
            0.0,
        )
        self.assertEqual(tracker.seen, {200, 201})
        self.assertEqual(tracker.peak_rss_kb, 40)
        self.assertEqual(tracker.history[-1], (0.0, 0.0, 0, 0))

    def test_self_parented_root_does_not_hide_child_that_later_detaches(self):
        tracker = TreeTracker(100)
        tracker.observe(
            {100: Proc(100, 500, 9.0, "root"), 200: Proc(100, 30, 1.0, "child")},
            0.0,
        )
        self.assertEqual(tracker.seen, {200})
        self.assertEqual(tracker.peak_rss_kb, 30)
        tracker.observe(
            {100: Proc(1, 500, 10.0, "root"), 200: Proc(1, 20, 2.0, "child")},
            0.5,
        )
        self.assertEqual(tracker.history[-1], (0.5, 2.0, 1, 20))

    def test_detached_cpu_accumulates_across_counter_drops(self):
        tracker = TreeTracker(
            100,
            match=lambda pid, proc: proc.cmd == "daemon",
            baseline={200: Proc(1, 30, 8.0, "daemon")},
        )
        samples = [
            ({200: Proc(1, 30, 10.0, "daemon")}, 2.0),
            ({}, 2.0),
            ({200: Proc(1, 30, 0.5, "replacement")}, 2.5),
            ({200: Proc(1, 30, 1.5, "replacement")}, 3.5),
            ({200: Proc(1, 30, 0.25, "replacement")}, 3.75),
        ]
        for now, (procs, expected_cpu) in enumerate(samples):
            tracker.observe(procs, now)
            self.assertEqual(tracker.history[-1][1], expected_cpu)
        self.assertEqual(tracker.detached_cpu_s(), 3.75)

    def test_first_detached_counter_below_baseline_counts_from_zero(self):
        tracker = TreeTracker(
            100,
            match=lambda pid, proc: pid == 200,
            baseline={200: Proc(1, 30, 8.0, "old daemon")},
        )
        tracker.observe({200: Proc(1, 30, 0.5, "new daemon")}, 0.0)
        tracker.observe({200: Proc(1, 30, 1.0, "new daemon")}, 0.5)
        self.assertEqual([sample[1] for sample in tracker.history], [0.5, 1.0])
        self.assertIsNone(tracker.quiet_at(0.0))


if __name__ == "__main__":
    unittest.main()
