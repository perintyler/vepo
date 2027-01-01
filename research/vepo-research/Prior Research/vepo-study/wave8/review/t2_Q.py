import json
import tempfile
import unittest
from pathlib import Path

import queue_report


def row_for(case, method, trial):
    labels = queue_report.CASES[case]
    quorum = 3 if case == "flake4" else 1
    runs = []
    for index in range(2 * quorum):
        injected = case == "flake4" and (index + trial) % 5 == 0
        runs.append({
            "set": labels, "pass": not injected, "injected": injected,
            "seconds": 0 if index == 0 else 0.125,
        })
    return {
        "case": case, "selected": labels, "labels": labels, "method": method,
        "accepted": labels, "strict_exit": 0, "trial": trial,
        "checks": quorum, "total": 2 * quorum, "select_s": 0.25,
        "wall_s": 1, "ok": True, "runs": runs,
    }


class QueueLedgerRegressionTests(unittest.TestCase):
    def test_legacy_validation_and_complete_ledger_trial_requirement(self):
        rows = [
            row_for(case, method, trial)
            for case in queue_report.CASES
            for method in queue_report.METHODS
            for trial in range(3)
        ]
        first = next(row for row in rows if
                     (row["case"], row["method"], row["trial"]) == ("clean4", "queue", 0))
        legacy = dict(first)
        del legacy["trial"]
        queue_report.validate(legacy)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text('{"noisy": false}', encoding="utf-8")
            ledger = path / "runs.jsonl"

            def write_rows():
                ledger.write_text("\n".join(map(json.dumps, rows)) + "\n",
                                  encoding="utf-8")

            write_rows()
            data, trials = queue_report.load(path)
            self.assertEqual(trials, [0, 1, 2])
            self.assertEqual(data["clean4", "queue"][0], first)

            del first["trial"]
            write_rows()
            with self.assertRaises(ValueError):
                queue_report.load(path)
            for invalid in (False, 0.0):
                with self.subTest(invalid=invalid):
                    first["trial"] = invalid
                    write_rows()
                    with self.assertRaises(ValueError):
                        queue_report.load(path)

    def test_flake_audit_rejects_integer_flags(self):
        row = row_for("flake4", "queue", 0)
        queue_report.validate(row)
        for index, value in ((-1, 1), (-2, 0)):
            with self.subTest(index=index):
                audit = row["runs"][index]
                previous = audit["injected"]
                audit["injected"] = value
                with self.assertRaises(ValueError):
                    queue_report.validate(row)
                audit["injected"] = previous

    def test_selection_and_wall_time_bounds(self):
        for select_s, wall_s in ((-0.0, 1), (1, 1.0), (2, 1)):
            with self.subTest(select_s=select_s, wall_s=wall_s):
                row = row_for("clean4", "queue", 0)
                row.update(select_s=select_s, wall_s=wall_s)
                with self.assertRaises(ValueError):
                    queue_report.validate(row)

    def test_last_audit_seconds_must_not_be_negative(self):
        row = row_for("clean4", "queue", 0)
        row["runs"][-1]["seconds"] = -1e-300
        with self.assertRaises(ValueError):
            queue_report.validate(row)
