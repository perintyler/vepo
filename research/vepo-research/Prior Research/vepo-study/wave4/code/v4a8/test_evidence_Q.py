"""Focused evidence for strict queue report input validation."""

import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def row():
    return {
        "case": "single4", "method": "queue", "labels": "abXc",
        "selected": "abc", "accepted": "abc",
        "runs": [
            {"set": "abXc", "pass": False, "seconds": 1},
            {"set": "abc", "pass": True, "seconds": 1},
            {"set": "abc", "pass": True, "seconds": 1},
        ],
        "checks": 2, "total": 3, "ok": True, "select_s": 2, "wall_s": 3,
    }


class StrictValidation(unittest.TestCase):
    def test_bad_numeric_and_boolean_fields(self):
        mutations = [
            lambda r: r.update(select_s=float("nan")),
            lambda r: r.update(wall_s=float("inf")),
            lambda r: r.update(select_s=True),
            lambda r: r.update(checks=True),
            lambda r: r.update(total=3.0),
            lambda r: r.update(ok=1),
            lambda r: r.update(trial=-1),
            lambda r: r["runs"][0].update(seconds=float("nan")),
            lambda r: r["runs"][0].update(seconds=True),
            lambda r: r["runs"][0].update(injected=0),
        ]
        for mutate in mutations:
            candidate = row()
            mutate(candidate)
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                report.validate(candidate)

    def test_legacy_optional_fields_and_large_integer(self):
        candidate = row()
        candidate["select_s"] = 10**1000
        candidate["wall_s"] = 10**1000 + 1
        report.validate(candidate)

    def test_load_requires_trial_even_for_legacy_row(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "load.json").write_text(json.dumps({"noisy": False}))
            candidate = row()
            (root / "runs.jsonl").write_text(json.dumps(candidate) + "\n")
            with self.assertRaises(ValueError):
                report.load(root)


if __name__ == "__main__":
    unittest.main()
