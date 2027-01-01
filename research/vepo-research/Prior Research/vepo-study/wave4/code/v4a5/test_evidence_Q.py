"""Exercise queue report validation at the ledger's JSON type boundaries."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import queue_report as report


def legacy_row():
    labels = report.CASES["clean4"]
    return {
        "case": "clean4",
        "method": "queue",
        "labels": labels,
        "selected": labels,
        "accepted": labels,
        "runs": [{"set": labels, "pass": True, "seconds": 0} for _ in range(2)],
        "checks": 1,
        "total": 2,
        "ok": True,
        "select_s": 1,
        "wall_s": 2.5,
    }


class QueueReportValidation(unittest.TestCase):
    def test_rejects_invalid_timings(self):
        for field in ("select_s", "wall_s", "seconds"):
            for value in (float("nan"), float("inf"), float("-inf"), True, "1", None, []):
                with self.subTest(field=field, value=value):
                    row = legacy_row()
                    record = row["runs"][0] if field == "seconds" else row
                    record[field] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_legacy_row_and_large_integer_timings(self):
        row = legacy_row()
        report.validate(row)
        big = 10**400
        row.update(select_s=big, wall_s=big + 1, trial=big)
        row["runs"][0].update(seconds=big, injected=False)
        report.validate(row)

    def test_rejects_non_integer_counts_and_bad_trials(self):
        for field, values in {
            "checks": (True, 1.0, "1"),
            "total": (False, 2.0, "2"),
            "trial": (False, 0.0, "0", -1, None),
        }.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    row = legacy_row()
                    row[field] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_rejects_numeric_boolean_fields(self):
        for field in ("ok", "injected"):
            for value in (1, 0, None, "true"):
                with self.subTest(field=field, value=value):
                    row = legacy_row()
                    record = row["runs"][0] if field == "injected" else row
                    record[field] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_load_requires_a_valid_trial(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "load.json").write_text(json.dumps({"noisy": False}))
            for fields in ({}, {"trial": False}, {"trial": 0.0}, {"trial": -1}):
                with self.subTest(fields=fields):
                    row = legacy_row()
                    row.update(fields)
                    (root / "runs.jsonl").write_text(json.dumps(row) + "\n")
                    with self.assertRaisesRegex(ValueError, "trial"):
                        report.load(root)


if __name__ == "__main__":
    unittest.main()
