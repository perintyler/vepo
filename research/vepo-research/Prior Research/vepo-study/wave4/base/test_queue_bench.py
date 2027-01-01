"""Tests of the queue benchmark's selection, isolation and accounting rules."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import queue_bench as bench
import queue_report as report
import queue_verify as verifier


class Search(unittest.TestCase):
    def test_budget_and_immutable_order(self):
        source = "PCXYAB"
        trials = list(bench.candidates(source, "AB", 21))
        self.assertEqual(len(trials), 21)
        self.assertEqual(trials.index("PCAB") + 1, 16)
        self.assertTrue(all(len(x) > 2 for x in trials))
        self.assertEqual(list(bench.candidates(source, "PCXYA", 21)), [])
        self.assertEqual(list(bench.candidates(source, "", 1)), ["CXYAB"])

    def test_confirm_and_replay_are_charged(self):
        b = bench.Batch.__new__(bench.Batch)
        b.labels = "PXCa"
        b.command = ["test"]
        b.ids = {k: "id-" + k for k in b.labels}
        output = json.dumps({"accepted": ["id-a"], "landed_oid": None, "solo_failures": {}})
        with (
            patch.object(b, "vepo", return_value=(3, output)) as queue,
            patch.object(b, "verify", side_effect=[False, False, True, True]) as checks,
        ):
            self.assertEqual(b.queue(True), "PCa")
            self.assertEqual(b.authoritative, "a")
            self.assertEqual(
                [c.args[0] for c in checks.call_args_list], ["PXCa", "XCa", "PCa", "PCa"]
            )
            self.assertNotIn("--land", queue.call_args.args)
        with (
            patch.object(b, "vepo", return_value=(3, output)),
            patch.object(b, "verify", return_value=True),
            self.assertRaisesRegex(RuntimeError, "did not reproduce"),
        ):
            b.queue(True)

    def test_flake_votes_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "trial.json"
            spec.write_text(json.dumps({"case": "flake4", "labels": "abcd", "round": 0}))
            with (
                patch.object(verifier, "identify", return_value="abcd"),
                patch.object(
                    verifier, "execute", side_effect=lambda _, inject: (not inject, "example")
                ),
            ):
                self.assertEqual(verifier.main(spec), 0)
                self.assertEqual(verifier.main(spec), 0)
            events = [json.loads(r) for r in spec.with_suffix(".jsonl").read_text().splitlines()]
            self.assertEqual([e["pass"] for e in events], [False, True, True, True, True, False])
            record = {
                "case": "flake4",
                "method": "bisect",
                "labels": "abcd",
                "selected": "abcd",
                "checks": 3,
                "total": 6,
                "runs": events,
                "trial": 0,
                "ok": True,
                "select_s": 1,
                "wall_s": 2,
            }
            report.validate(record)
            events[0]["pass"] = True
            with self.assertRaises(ValueError):
                report.validate(record)

    def test_unexpected_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a").write_text("0")
            spec = {
                "base": verifier.manifest(root, True),
                "edits": {"A": ["a", verifier.digest(b"1")]},
                "case": "fixture6",
            }
            with patch.object(Path, "cwd", return_value=root):
                self.assertEqual(verifier.identify(spec), "")
                (root / "a").write_text("1")
                self.assertEqual(verifier.identify(spec), "A")
                (root / "a").write_text("2")
                with self.assertRaises(ValueError):
                    verifier.identify(spec)

    def test_missing_audit_and_failed_audit(self):
        row = {
            "case": "single4",
            "method": "queue",
            "labels": "abXc",
            "selected": "abc",
            "accepted": "abc",
            "runs": [
                {"set": s, "pass": ok, "seconds": 1}
                for s, ok in [("abXc", False), ("abc", True), ("abc", True)]
            ],
            "checks": 2,
            "total": 3,
            "ok": True,
            "select_s": 2,
            "wall_s": 3,
        }
        report.validate(row)
        row["runs"][-1]["pass"] = False
        with self.assertRaises(ValueError):
            report.validate(row)
        row["ok"] = False
        report.validate(row)
        row["runs"].pop()
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_refuse_noise_and_partial_matrix(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "runs.jsonl").write_text("")
            for noisy in (True, False):
                (root / "load.json").write_text(json.dumps({"noisy": noisy}))
                with self.assertRaises(ValueError):
                    report.load(root)


if __name__ == "__main__":
    unittest.main()
