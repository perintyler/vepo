import copy
import json
import tempfile
import unittest
from pathlib import Path

from queue_report import CASES, load, validate


def clean_row():
    labels = CASES["clean4"]
    return {
        "case": "clean4",
        "selected": labels,
        "labels": labels,
        "method": "queue",
        "accepted": labels,
        "checks": 1,
        "total": 2,
        "select_s": 1,
        "wall_s": 2,
        "ok": True,
        "runs": [{"set": labels, "pass": True, "seconds": 1} for _ in range(2)],
    }


class QueueReportTests(unittest.TestCase):
    def test_legacy_row_and_large_json_integers(self):
        row = clean_row()
        validate(row)
        row.update(select_s=10**500, wall_s=10**500 + 1)
        row["runs"][0]["seconds"] = 10**500
        validate(row)

    def test_timing_fields_require_finite_numbers(self):
        for key in ("select_s", "wall_s", "seconds"):
            for value in (True, "1", None, float("nan"), float("inf"), float("-inf")):
                with self.subTest(key=key, value=value):
                    row = clean_row()
                    target = row["runs"][0] if key == "seconds" else row
                    target[key] = value
                    with self.assertRaises(ValueError):
                        validate(row)

    def test_typed_fields(self):
        for key, value in (
            ("checks", True), ("checks", 1.0), ("total", 2.0), ("ok", 1),
            ("trial", -1), ("trial", True), ("trial", 0.0),
        ):
            with self.subTest(key=key, value=value):
                row = clean_row()
                row[key] = value
                with self.assertRaises(ValueError):
                    validate(row)
        row = clean_row()
        row["runs"][0]["injected"] = 0
        with self.assertRaises(ValueError):
            validate(row)

    def test_flake_requires_injected_and_trial(self):
        labels = CASES["flake4"]
        row = clean_row()
        row.update(case="flake4", selected=labels, labels=labels, accepted=labels, trial=0, checks=3, total=6)
        row["runs"] = [
            {"set": labels, "pass": i % 5 != 0, "injected": i % 5 == 0, "seconds": 1}
            for i in range(6)
        ]
        validate(row)
        for key in ("trial", "injected"):
            with self.subTest(key=key):
                malformed = copy.deepcopy(row)
                del (malformed if key == "trial" else malformed["runs"][0])[key]
                with self.assertRaises(ValueError):
                    validate(malformed)

    def test_load_requires_trial_on_every_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text(json.dumps({"noisy": False}))
            (path / "runs.jsonl").write_text(json.dumps(clean_row()) + "\n")
            with self.assertRaisesRegex(ValueError, "trial"):
                load(path)
