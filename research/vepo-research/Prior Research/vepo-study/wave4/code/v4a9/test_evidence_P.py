import unittest

from proc_sampler import Proc, TreeTracker


class TreeTrackerEvidence(unittest.TestCase):
    def test_root_and_ancestors_excluded_during_cycles(self):
        for parent in (10, 20):
            with self.subTest(parent=parent):
                tracker = TreeTracker(10, match=lambda _, proc: proc.cmd == "match")
                tracker.observe(
                    {
                        10: Proc(parent, 100, 9, "match"),
                        20: Proc(10, 200, 8, "match"),
                        30: Proc(10, 7, 6, "child"),
                        40: Proc(30, 3, 5, "grandchild"),
                    },
                    0,
                )
                expected = {20, 30, 40} if parent == 10 else {30, 40}
                self.assertEqual(tracker.seen, expected)
                self.assertEqual(tracker.peak_rss_kb, 210 if parent == 10 else 10)
                self.assertEqual(tracker.detached_cpu_s(), 0)
                self.assertEqual(tracker.history[-1][2:], (0, 0))

    def test_detached_resets_keep_already_charged_cpu(self):
        tracker = TreeTracker(
            10, match=lambda *_: True, baseline={20: Proc(1, 5, 10, "daemon")}
        )
        for now, cpu in enumerate((12, 15, 1, 3, 0, 4)):
            tracker.observe({20: Proc(1, 5, cpu, "daemon")}, now)
        tracker.observe({}, 6)

        self.assertEqual([sample[1] for sample in tracker.history], [2, 5, 6, 8, 8, 12, 12])
        self.assertEqual(tracker.peak_rss_kb, 5)
        self.assertEqual(tracker.quiet_at(6), 6)

    def test_first_detached_sample_below_baseline_counts_from_zero(self):
        tracker = TreeTracker(10, baseline={20: Proc(10, 5, 10, "worker")})
        tracker.observe({20: Proc(10, 5, 0, "worker")}, 0)
        tracker.observe({20: Proc(1, 5, 2, "worker")}, 1)
        tracker.observe({20: Proc(1, 5, 3, "worker")}, 2)

        self.assertEqual([sample[1] for sample in tracker.history], [0, 2, 3])
        self.assertEqual(tracker.history[-1][2:], (1, 5))


if __name__ == "__main__":
    unittest.main()
