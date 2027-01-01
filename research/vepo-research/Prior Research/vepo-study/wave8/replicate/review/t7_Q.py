import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def observation(case="clean4", method="queue", trial=0):
    labels = report.CASES[case]
    flaky = case == "flake4"
    quorum = 3 if flaky else 1
    runs = []
    for i in range(2 * quorum):
        injected = flaky and (i + trial) % 5 == 0
        run = {"set": labels, "pass": not injected, "seconds": 0.0}
        if flaky:
            run["injected"] = injected
        runs.append(run)
    return {
        "case": case, "method": method, "trial": trial, "labels": labels,
        "accepted": labels, "selected": labels, "strict_exit": 0,
        "checks": quorum, "total": len(runs), "ok": True,
        "select_s": 0.25, "wall_s": 1, "runs": runs,
    }


class QueueReportBoundaryTests(unittest.TestCase):
    def test_late_flake_runs_are_checked_and_huge_trial_is_exact(self):
        trial = 10**400 + 1
        row = observation("flake4", trial=trial)
        report.validate(row)
        for key, values in (
            ("seconds", (False, -0.25, float("nan"), float("inf"))),
            ("injected", (None, 0, "false")),
        ):
            for value in values:
                with self.subTest(key=key, value=value):
                    row = observation("flake4", trial=trial)
                    row["runs"][-1][key] = value
                    with self.assertRaises(ValueError):
                        report.validate(row)

    def test_legacy_audit_still_enforces_range_and_verdict(self):
        for changes in (
            {"select_s": 0},
            {"wall_s": 0.25},
            {"checks": 0},
            {"ok": False},
        ):
            with self.subTest(changes=changes):
                row = observation()
                del row["trial"]
                report.validate(row)
                row.update(changes)
                with self.assertRaises(ValueError):
                    report.validate(row)

    def test_invalid_trial_in_last_ledger_row_is_rejected(self):
        rows = [
            observation(case, method, trial)
            for case in report.CASES
            for method in report.METHODS
            for trial in range(3)
        ]
        last = observation(trial=2)
        rows = [row for row in rows if (
            row["case"], row["method"], row["trial"]
        ) != ("clean4", "queue", 2)]
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "load.json").write_text('{"noisy": false}', encoding="utf-8")
            ledger = directory / "runs.jsonl"
            prefix = "".join(json.dumps(row) + "\n" for row in rows)
            ledger.write_text(prefix + json.dumps(last) + "\n", encoding="utf-8")
            data, trials = report.load(directory)
            self.assertEqual(trials, [0, 1, 2])
            self.assertEqual(data["clean4", "queue"][2], last)
            for value in (None, True, 2.0, "2", -2):
                with self.subTest(trial=value):
                    invalid = dict(last, trial=value)
                    ledger.write_text(prefix + json.dumps(invalid) + "\n", encoding="utf-8")
                    with self.assertRaises(ValueError):
                        report.load(directory)
