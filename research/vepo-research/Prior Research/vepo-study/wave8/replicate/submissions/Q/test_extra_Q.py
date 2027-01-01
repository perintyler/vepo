import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def observation(case="clean4", method="queue", trial=0):
    labels = report.CASES[case]
    flake = case == "flake4"
    runs = []
    for index in range(6 if flake else 2):
        injected = flake and (index + trial) % 5 == 0
        run = {"set": labels, "pass": not injected, "seconds": 0.0}
        if flake:
            run["injected"] = injected
        runs.append(run)
    return dict(case=case, method=method, trial=trial, labels=labels,
                selected=labels, accepted=labels, strict_exit=0, runs=runs,
                checks=len(runs) // 2, total=len(runs), ok=True,
                select_s=0.5, wall_s=0.75)


class QueueLedgerBoundaryTests(unittest.TestCase):
    def test_legacy_float_timings(self):
        row = observation()
        del row["trial"]
        row["runs"][-1].update(seconds=-0.0, injected=False)
        report.validate(row)

    def test_audit_timing_ranges(self):
        for field, value in (("select_s", -0.0), ("wall_s", 0.5),
                             ("seconds", -0.125), ("seconds", float("inf")),
                             ("seconds", False)):
            with self.subTest(field=field, value=value):
                row = observation()
                target = row["runs"][-1] if field == "seconds" else row
                target[field] = value
                with self.assertRaises(ValueError):
                    report.validate(row)

    def test_boolean_flags(self):
        row = observation()
        row["runs"][-1]["pass"] = False
        row["ok"] = False
        report.validate(row)
        row["ok"] = 0.0
        with self.assertRaises(ValueError):
            report.validate(row)

        row = observation("flake4", trial=1)
        report.validate(row)
        row["runs"][4]["injected"] = 1
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_flaky_runs_require_whole_quorum_batches(self):
        row = observation("flake4", trial=1)
        row["runs"].append(dict(row["runs"][-1]))
        row.update(checks=4, total=7)
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_ledger_rejects_numeric_trial_aliases(self):
        rows = [observation(case, method, trial)
                for trial in range(3) for case in report.CASES
                for method in report.METHODS]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "load.json").write_text('{"noisy": false}', encoding="utf-8")
            ledger = path / "runs.jsonl"

            def load(items):
                ledger.write_text("".join(json.dumps(row) + "\n" for row in items),
                                  encoding="utf-8")
                return report.load(path)

            _, trials = load(rows)
            self.assertEqual(trials, [0, 1, 2])
            for trial, invalid in ((0, 0.0), (1, True)):
                with self.subTest(trial=trial, invalid=invalid):
                    changed = [dict(row, trial=invalid)
                               if (row["case"], row["method"], row["trial"])
                               == ("clean4", "rescue", trial) else row for row in rows]
                    with self.assertRaises(ValueError):
                        load(changed)
