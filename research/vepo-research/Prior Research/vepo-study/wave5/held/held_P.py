"""Held-out process-accounting tests using only synthetic snapshots."""

import unittest

from proc_sampler import Proc, TreeTracker


ROOT = 100
PARENT = 50
GRANDPARENT = 25
CHILD = 200
HELPER = 201
DAEMON = 300
DAEMON_CHILD = 301


def proc(ppid, rss, cpu=0.0, cmd=""):
    return Proc(ppid, rss, cpu, cmd)


def daemon_snapshot(cpu):
    return {
        ROOT: proc(PARENT, 900, 80),
        PARENT: proc(1, 800, 70),
        DAEMON: proc(1, 40, cpu, "matched"),
    }


def tracked_daemon(baseline=None):
    return TreeTracker(ROOT, lambda pid, record: record.cmd == "matched", baseline)


class HeldProcessAccounting(unittest.TestCase):
    def test_matching_root_and_ordinary_ancestors_are_excluded(self):
        tracker = TreeTracker(ROOT, lambda pid, record: pid in {GRANDPARENT, PARENT, ROOT})
        tracker.observe(
            {
                ROOT: proc(PARENT, 900, 80),
                PARENT: proc(GRANDPARENT, 800, 70),
                GRANDPARENT: proc(1, 700, 60),
                CHILD: proc(ROOT, 31, 7),
                HELPER: proc(CHILD, 13, 2),
            },
            0,
        )
        self.assertEqual(tracker.peak_rss_kb, 44)
        self.assertEqual(tracker.history[-1], (0, 0.0, 0, 0))

    def test_root_self_parent_excluded_with_child_and_grandchild(self):
        tracker = TreeTracker(ROOT, lambda pid, record: pid == ROOT)
        tracker.observe(
            {
                ROOT: proc(ROOT, 900, 80),
                CHILD: proc(ROOT, 31, 7),
                HELPER: proc(CHILD, 13, 2),
            },
            0,
        )
        self.assertEqual(tracker.peak_rss_kb, 44)
        self.assertEqual(tracker.history[-1], (0, 0.0, 0, 0))

    def test_transient_cycle_excludes_every_ancestor_and_keeps_children(self):
        tracker = TreeTracker(ROOT, lambda pid, record: pid in {GRANDPARENT, PARENT, ROOT})
        tracker.observe(
            {
                ROOT: proc(PARENT, 900, 80),
                PARENT: proc(GRANDPARENT, 800, 70),
                GRANDPARENT: proc(ROOT, 700, 60),
                CHILD: proc(ROOT, 31, 7),
                HELPER: proc(CHILD, 13, 2),
            },
            0,
        )
        self.assertEqual(tracker.peak_rss_kb, 44)
        self.assertEqual(tracker.history[-1], (0, 0.0, 0, 0))

    def test_cycle_does_not_seed_detached_tracking_for_a_former_ancestor(self):
        tracker = TreeTracker(ROOT)
        tracker.observe(
            {
                ROOT: proc(PARENT, 900, 80),
                PARENT: proc(ROOT, 800, 70),
                CHILD: proc(ROOT, 31, 7),
            },
            0,
        )
        tracker.observe(
            {
                ROOT: proc(GRANDPARENT, 800, 81),
                GRANDPARENT: proc(1, 700, 50),
                PARENT: proc(1, 500, 71),
                CHILD: proc(1, 32, 8),
            },
            1,
        )
        self.assertEqual(tracker.history[-1], (1, 8.0, 1, 32))

    def test_detached_counter_decrease_starts_new_lifetime(self):
        tracker = tracked_daemon()
        for now, cpu in enumerate((11.0, 12.0, 0.25, 1.75)):
            tracker.observe(daemon_snapshot(cpu), now)
        self.assertEqual([row[1] for row in tracker.history], [11.0, 12.0, 12.25, 13.75])
        self.assertEqual(tracker.detached_cpu_s(), 13.75)

    def test_counter_decrease_is_detected_above_original_baseline(self):
        tracker = tracked_daemon(baseline=daemon_snapshot(10))
        for now, cpu in enumerate((15.0, 12.0, 13.0)):
            tracker.observe(daemon_snapshot(cpu), now)
        self.assertEqual([row[1] for row in tracker.history], [5.0, 17.0, 18.0])

    def test_first_detached_sample_below_baseline_starts_at_zero(self):
        tracker = tracked_daemon(baseline=daemon_snapshot(20))
        for now, cpu in enumerate((0.75, 1.25)):
            tracker.observe(daemon_snapshot(cpu), now)
        self.assertEqual([row[1] for row in tracker.history], [0.75, 1.25])

    def test_independent_resets_and_disappearance_preserve_total_cpu(self):
        tracker = tracked_daemon()
        for now, first_cpu, second_cpu in ((0, 8, 4), (1, 1, 5), (2, None, 0), (3, None, 2)):
            snapshot = daemon_snapshot(first_cpu if first_cpu is not None else 0)
            snapshot[DAEMON_CHILD] = proc(DAEMON if first_cpu is not None else 1, 12, second_cpu)
            if first_cpu is None:
                del snapshot[DAEMON]
            tracker.observe(snapshot, now)
        self.assertEqual([row[1] for row in tracker.history], [12.0, 14.0, 14.0, 16.0])

    def test_reset_after_missing_snapshot_preserves_previous_cpu(self):
        tracker = tracked_daemon()
        tracker.observe(daemon_snapshot(6), 0)
        tracker.observe({}, 1)
        tracker.observe(daemon_snapshot(2), 2)
        self.assertEqual([row[1] for row in tracker.history], [6.0, 6.0, 8.0])

    def test_tracked_pid_is_excluded_while_an_ancestor(self):
        tracker = tracked_daemon()
        tracker.observe(daemon_snapshot(6), 0)
        tracker.observe(
            {
                ROOT: proc(DAEMON, 900, 80),
                DAEMON: proc(ROOT, 400, 7, "matched"),
                CHILD: proc(ROOT, 31, 2),
            },
            1,
        )
        self.assertEqual(tracker.peak_rss_kb, 40)
        self.assertEqual(tracker.history[-1], (1, 6.0, 0, 0))

    def test_baseline_rss_and_equal_cpu_control(self):
        tracker = tracked_daemon(baseline=daemon_snapshot(6))
        for now, cpu in enumerate((6, 7.5, 7.5, 8)):
            snapshot = daemon_snapshot(cpu)
            snapshot[CHILD] = proc(ROOT, 31, 3)
            snapshot[DAEMON_CHILD] = proc(DAEMON, 12, 0.5)
            tracker.observe(snapshot, now)
        self.assertEqual(tracker.peak_rss_kb, 83)
        self.assertEqual([row[1] for row in tracker.history], [0.5, 2.0, 2.0, 2.5])
        self.assertEqual([row[2:] for row in tracker.history], [(2, 52)] * 4)

    def test_reparented_child_uses_baseline_and_remains_tracked(self):
        tracker = TreeTracker(ROOT, baseline={CHILD: proc(ROOT, 31, 6)})
        parent_tree = {ROOT: proc(PARENT, 900, 80), PARENT: proc(1, 800, 70)}
        tracker.observe({**parent_tree, CHILD: proc(ROOT, 31, 6.5)}, 0)
        tracker.observe({**parent_tree, CHILD: proc(1, 32, 7.5)}, 1)
        tracker.observe(parent_tree, 2)
        self.assertEqual(tracker.history, [(0, 0.0, 0, 0), (1, 1.5, 1, 32), (2, 1.5, 0, 0)])
        self.assertEqual(tracker.peak_rss_kb, 32)

    def test_quiet_preserves_window_and_empty_snapshot_behavior(self):
        tracker = tracked_daemon()
        for now, cpu in ((0, 0), (0.5, 0.5), (1, 0.5)):
            tracker.observe(daemon_snapshot(cpu), now)
        self.assertEqual(tracker.quiet_at(0), 0.5)
        self.assertIsNone(tracker.quiet_at(1))
        tracker.observe({}, 1.25)
        self.assertEqual(tracker.quiet_at(1), 1.25)

    def test_counter_reset_cpu_is_counted_in_quiet_window(self):
        tracker = tracked_daemon()
        tracker.observe(daemon_snapshot(8), 0)
        tracker.observe(daemon_snapshot(0.25), 0.5)
        self.assertIsNone(tracker.quiet_at(0))
        tracker.observe(daemon_snapshot(0.25), 1)
        self.assertEqual(tracker.quiet_at(0), 0.5)


if __name__ == "__main__":
    unittest.main()
