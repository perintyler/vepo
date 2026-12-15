#!/usr/bin/env python3
"""Unit tests for the pure parts of the Delta sequence benchmark."""
import unittest

from slot_sequence_bench import SEQUENCE, STATES, contents, payback, report, summarize


def run(method, pass_ms, alloc=10.0, warmup=False, error=None):
    steps = [dict(state="a", ready_ms=1.0, build_ms=pass_ms - 2, probe_ms=1.0, pass_ms=pass_ms, rewritten=1)] * 2
    row = dict(method=method, round=0, warmup=warmup, transitions=steps, alloc_ms=alloc, cold_build_ms=100.0,
               teardown_ms=5.0, sequence_ms=pass_ms * 2, total_ms=alloc + 105 + pass_ms * 2)
    if error:
        row["error"] = error
    return row


class SequenceTest(unittest.TestCase):
    def test_sequence_visits_known_states_and_returns_home(self):
        for states in STATES.values():
            self.assertLessEqual(set(SEQUENCE), set(states))
        self.assertEqual(SEQUENCE[-1], "a")
        # The stale-build trap: v1 -> v2 -> v1.
        self.assertIn(["a", "a2", "a"], [SEQUENCE[i:i + 3] for i in range(len(SEQUENCE) - 2)])

    def test_contents_composes_disjoint_parents(self):
        states = {"a": (("base",), [("x", "one", "ONE")]), "b1": (("a",), [("y", "two", "TWO")]),
                  "b2": (("a",), [("z", "three", "THREE")]), "c": (("b1", "b2"), [])}
        files = contents({"x": "one", "y": "two", "z": "three"}, states)
        self.assertEqual(files["c"], {"x": "ONE", "y": "TWO", "z": "THREE"})
        self.assertEqual(files["b1"]["z"], "three")

    def test_contents_rejects_ambiguous_anchor_and_overlap(self):
        with self.assertRaises(ValueError):
            contents({"x": "one one"}, {"a": (("base",), [("x", "one", "ONE")])})
        overlap = {"l": (("base",), [("x", "one", "L")]), "r": (("base",), [("x", "one", "R")]), "c": (("l", "r"), [])}
        with self.assertRaises(ValueError):
            contents({"x": "one"}, overlap)

    def test_summary_ignores_warmup_and_failed_runs(self):
        data = dict(runs=[run("live", 50.0, warmup=True), run("live", 40.0), run("live", 999.0, error="boom")])
        self.assertEqual(summarize(data)["live"]["runs"], 1)
        self.assertEqual(summarize(data)["live"]["pass_ms"], 40.0)

    def test_payback(self):
        data = dict(runs=[run("worktree", 60.0, alloc=10.0), run("live", 50.0, alloc=110.0),
                          run("reopen", 70.0, alloc=110.0), run("plain", 60.0, alloc=5.0)])
        summary = summarize(data)
        self.assertEqual(payback(summary, "live"), 10.0)   # 100 ms extra setup, 10 ms saved per transition
        self.assertIsNone(payback(summary, "reopen"))       # slower and costlier: never
        self.assertEqual(payback(summary, "plain"), 0)      # no extra setup to repay

    def test_report_lists_failures(self):
        data = dict(fixture="ripgrep", revision="abc", machine=dict(platform="test", cpus=1), rounds=1, warmup=0,
                    sequence=SEQUENCE, stale_trap=None, runs=[run("worktree", 60.0), run("live", 1.0, error="boom")])
        text = report(data)
        self.assertIn("| worktree | 2 |", text)
        self.assertIn("FAILED live round 0: boom", text)


if __name__ == "__main__":
    unittest.main()
