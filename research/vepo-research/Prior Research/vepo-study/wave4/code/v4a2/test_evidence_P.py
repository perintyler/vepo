import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proc_sampler as ps


def table(root_ppid=50, **items):
    rows = {1: ps.Proc(0, 1, 0, "init"), 50: ps.Proc(1, 1, 0, "shell"),
            100: ps.Proc(root_ppid, 5, 1, "harness")}
    for name, (parent, cpu) in items.items():
        rows[int(name)] = ps.Proc(parent, 10, cpu, "worker")
    return rows


class TreeTrackerEvidence(unittest.TestCase):
    def test_root_self_parent_and_ancestor_cycle_are_excluded(self):
        tracker = ps.TreeTracker(100)
        tracker.observe(table(root_ppid=100, **{"100": (100, 1), "101": (100, 2)}), 0)
        self.assertEqual(tracker.peak_rss_kb, 10)
        self.assertEqual(tracker.seen, {101})

        tracker = ps.TreeTracker(100)
        tracker.observe(table(root_ppid=101, **{"101": (100, 3), "102": (101, 4)}), 0)
        self.assertEqual(tracker.peak_rss_kb, 10)
        self.assertEqual(tracker.seen, set())

    def test_detached_charge_survives_counter_drop_and_restarts_at_zero(self):
        tracker = ps.TreeTracker(100)
        for i, cpu in enumerate((5, 6, 1, 2, 0.5, 1)):
            tracker.observe(table(**{"200": (1, cpu)}), i)
            self.assertGreaterEqual(tracker.detached_cpu_s(), 0)
            if i:
                self.assertGreaterEqual(tracker.detached_cpu_s(), previous)
            previous = tracker.detached_cpu_s()
        self.assertEqual(tracker.detached_cpu_s(), 8)

    def test_lower_than_baseline_first_detached_sample_starts_at_zero(self):
        baseline = table(**{"200": (1, 8)})
        tracker = ps.TreeTracker(100, baseline=baseline)
        tracker.observe(table(**{"200": (1, 2)}), 0)
        self.assertEqual(tracker.detached_cpu_s(), 0)
        tracker.observe(table(**{"200": (1, 3)}), 1)
        self.assertEqual(tracker.detached_cpu_s(), 1)


if __name__ == "__main__":
    unittest.main()
