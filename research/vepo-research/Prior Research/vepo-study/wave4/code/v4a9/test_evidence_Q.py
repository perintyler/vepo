import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def legacy_row():
    labels = report.CASES["clean4"]
    return {
        "case": "clean4",
        "method": "bisect",
        "labels": labels,
        "selected": labels,
        "checks": 1,
        "total": 2,
        "runs": [{"set": labels, "pass": True, "seconds": 0} for _ in range(2)],
        "ok": True,
        "select_s": 1,
        "wall_s": 2,
    }


class QueueReportEvidence(unittest.TestCase):
    def test_timing_fields_reject_nonfinite_and_nonnumeric_values(self):
        for field in ("select_s", "wall_s", "seconds"):
            for value in (float("nan"), float("inf"), -float("inf"), "3", None, True):
                with self.subTest(field=field, value=value):
                    row = legacy_row()
                    timing = row["runs"][0] if field == "seconds" else row
                    timing[field] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_huge_integer_timings_and_legacy_rows_are_valid(self):
        row = legacy_row()
        huge = 10**400
        row.update(select_s=huge, wall_s=huge + 1)
        row["runs"][0]["seconds"] = huge
        report.validate(row)

    def test_numeric_and_boolean_fields_require_exact_types(self):
        for field, values in {
            "checks": (1.0, True, "1"),
            "total": (2.0, False, "2"),
            "trial": (-1, 0.0, False, None, "0"),
            "ok": (1, "true", None),
            "injected": (0, "false", None),
        }.items():
            for value in values:
                with self.subTest(field=field, value=value):
                    row = legacy_row()
                    target = row["runs"][0] if field == "injected" else row
                    target[field] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_flake_quorum_and_boolean_injection_schedule(self):
        row = legacy_row()
        labels = report.CASES["flake4"]
        runs = [
            {"set": labels, "pass": i % 5 != 0, "seconds": 0, "injected": i % 5 == 0}
            for i in range(6)
        ]
        row.update(case="flake4", labels=labels, selected=labels, checks=3, total=6, trial=0, runs=runs)
        report.validate(row)
        runs[0]["injected"] = 1
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_load_requires_trial_on_every_row(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "load.json").write_text('{"noisy": false}', encoding="utf-8")
            for row in (legacy_row(), dict(legacy_row(), trial=False), []):
                with self.subTest(row=row):
                    (root / "runs.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "trial"):
                        report.load(root)


if __name__ == "__main__":
    unittest.main()
