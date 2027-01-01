import json
import tempfile
import unittest
from pathlib import Path

from queue_report import CASES, load, validate


def clean_row():
    labels = CASES["clean4"]
    return {
        "case": "clean4",
        "method": "queue",
        "labels": labels,
        "selected": labels,
        "accepted": labels,
        "checks": 1,
        "total": 2,
        "select_s": 0.5,
        "wall_s": 1,
        "ok": True,
        "runs": [
            {"set": labels, "pass": True, "seconds": 0},
            {"set": labels, "pass": True, "seconds": 0.25},
        ],
    }


class QueueReportValidationTests(unittest.TestCase):
    def test_rejects_invalid_timing_values(self):
        for field in ("select_s", "wall_s", "seconds"):
            for value in (float("nan"), float("inf"), -float("inf"), True, "1", None):
                with self.subTest(field=field, value=value):
                    row = clean_row()
                    target = row["runs"][0] if field == "seconds" else row
                    target[field] = value
                    with self.assertRaises(ValueError):
                        validate(row)

    def test_accepts_huge_integers_and_legacy_rows(self):
        row = clean_row()
        validate(row)
        row["select_s"] = 10**400
        row["wall_s"] = row["select_s"] + 1
        row["runs"][0]["seconds"] = row["select_s"]
        validate(row)

    def test_rejects_noninteger_counts_and_invalid_trial(self):
        for field, values in (
            ("checks", (1.0, True, "1")),
            ("total", (2.0, True, "2")),
            ("trial", (0.0, False, -1, "0", None)),
        ):
            for value in values:
                with self.subTest(field=field, value=value):
                    row = clean_row()
                    row[field] = value
                    with self.assertRaises(ValueError):
                        validate(row)

    def test_rejects_nonboolean_verdict_and_injected_flag(self):
        for value in (1, 0, "true", None):
            with self.subTest(value=value):
                row = clean_row()
                row["ok"] = value
                with self.assertRaises(ValueError):
                    validate(row)
                row = clean_row()
                row["runs"][0]["injected"] = value
                with self.assertRaises(ValueError):
                    validate(row)

    def test_flaky_rows_require_trial_and_injected_flags(self):
        row = clean_row()
        labels = CASES["flake4"]
        row.update(
            case="flake4",
            labels=labels,
            selected=labels,
            accepted=labels,
            checks=3,
            total=6,
            trial=0,
            runs=[
                {
                    "set": labels,
                    "pass": i % 5 != 0,
                    "seconds": 0,
                    "injected": i % 5 == 0,
                }
                for i in range(6)
            ],
        )
        validate(row)
        del row["runs"][0]["injected"]
        with self.assertRaises(ValueError):
            validate(row)
        row["runs"][0]["injected"] = True
        del row["trial"]
        with self.assertRaises(ValueError):
            validate(row)

    def test_load_rejects_ledger_rows_without_valid_trial(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            (run_dir / "load.json").write_text(json.dumps({"noisy": False}))
            for trial_fields in ({}, {"trial": False}, {"trial": -1}, {"trial": 0.0}):
                with self.subTest(trial_fields=trial_fields):
                    row = clean_row()
                    row.update(trial_fields)
                    (run_dir / "runs.jsonl").write_text(json.dumps(row) + "\n")
                    with self.assertRaisesRegex(ValueError, "trial"):
                        load(run_dir)


if __name__ == "__main__":
    unittest.main()
