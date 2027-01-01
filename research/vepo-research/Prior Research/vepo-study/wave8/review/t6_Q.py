import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def observation(case="clean4", method="queue", trial=0, count=None):
    labels = report.CASES[case]
    flaky = case == "flake4"
    quorum = 3 if flaky else 1
    if count is None:
        count = 2 * quorum
    runs = []
    for index in range(count):
        injected = flaky and (trial + index) % 5 == 0
        run = {"set": labels, "pass": not injected, "seconds": 0}
        if flaky:
            run["injected"] = injected
        runs.append(run)
    return {
        "case": case, "method": method, "trial": trial, "labels": labels,
        "selected": labels, "accepted": labels, "strict_exit": 0,
        "select_s": 0.25, "wall_s": 1.5, "total": count, "checks": count - quorum,
        "ok": True, "runs": runs,
    }


class QueueReportBoundaryTests(unittest.TestCase):
    def test_legacy_false_verdict_and_zero_duration_audit(self):
        row = observation()
        del row["trial"]
        row["runs"][-1]["pass"] = False
        row["ok"] = False
        report.validate(row)
        for value in (0, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                report.validate(dict(row, ok=value))

    def test_audit_timing_and_optional_injection_types(self):
        for key, value in (
            ("seconds", False), ("seconds", []), ("seconds", -0.01),
            ("seconds", float("nan")), ("injected", None), ("injected", "false"),
        ):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                row = observation()
                row["runs"][-1][key] = value
                report.validate(row)

    def test_timing_order_is_strict(self):
        for select_s, wall_s in ((0, 1), (1, 1), (1.5, 1)):
            with self.subTest(select_s=select_s, wall_s=wall_s):
                with self.assertRaises(ValueError):
                    report.validate(dict(observation(), select_s=select_s, wall_s=wall_s))

    def test_flaky_quorum_requires_full_batches(self):
        report.validate(observation(case="flake4", trial=2, count=9))
        for count in (3, 5, 7, 8):
            with self.subTest(count=count), self.assertRaises(ValueError):
                report.validate(observation(case="flake4", trial=2, count=count))

    def test_flaky_audit_requires_schedule_and_majority(self):
        row = observation(case="flake4", trial=2)
        report.validate(row)
        with self.assertRaises(ValueError):
            report.validate(dict(row, ok=False))
        row["runs"][3].update({"injected": False, "pass": True})
        row["runs"][4].update({"injected": True, "pass": False})
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_load_trial_type_in_an_otherwise_complete_ledger(self):
        rows = [
            observation(case, method, trial)
            for case in report.CASES for method in report.METHODS for trial in range(3)
        ]
        target = next(row for row in rows if row["case"] == "clean4"
                      and row["method"] == "rescue" and row["trial"] == 0)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "load.json").write_text('{"noisy": false}')
            ledger = root / "runs.jsonl"

            def write_ledger():
                ledger.write_text("\n".join(map(json.dumps, rows)) + "\n")

            write_ledger()
            self.assertEqual(report.load(root)[1], [0, 1, 2])
            for value in (False, 0.0, "0", -1, None):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    target["trial"] = value
                    write_ledger()
                    report.load(root)
