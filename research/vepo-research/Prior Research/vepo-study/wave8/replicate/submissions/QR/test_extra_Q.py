import json
import tempfile
import unittest
from pathlib import Path

import queue_report as report


def observation(case, method, trial):
    labels = report.CASES[case]
    quorum = 3 if case == "flake4" else 1
    runs = []
    for index in range(2 * quorum):
        injected = quorum == 3 and (index + trial) % 5 == 0
        runs.append(dict(set=labels, seconds=0, injected=injected,
                         **{"pass": not injected}))
    return dict(case=case, method=method, labels=labels, selected=labels,
                accepted=labels, strict_exit=0, trial=trial, checks=quorum,
                total=len(runs), select_s=0.125, wall_s=0.25,
                runs=runs, ok=True)


class QueueLedgerBoundaries(unittest.TestCase):
    def test_bad_trial_in_otherwise_complete_ledger(self):
        rows = [observation(case, method, trial)
                for case in report.CASES for method in report.METHODS
                for trial in range(3)]
        idx = next(i for i, row in enumerate(rows)
                   if row["case"] == "clean4" and row["method"] == "rescue"
                   and row["trial"] == 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "load.json").write_text('{"noisy": false}', encoding="utf-8")
            ledger = path / "runs.jsonl"

            def write(replacement):
                ledger.write_text(
                    "\n".join(json.dumps(replacement if i == idx else row)
                              for i, row in enumerate(rows)) + "\n",
                    encoding="utf-8",
                )

            write(rows[idx])
            _, trials = report.load(path)
            self.assertEqual(trials, [0, 1, 2])
            missing = dict(rows[idx])
            del missing["trial"]
            for row in (missing, *(dict(rows[idx], trial=value)
                                   for value in (True, 1.0, "1", None, -1))):
                with self.subTest(trial=row.get("trial", "missing")):
                    write(row)
                    with self.assertRaises(ValueError):
                        report.load(path)

    def test_inclusive_and_exclusive_timing_limits(self):
        row = observation("clean4", "queue", 0)
        row["runs"][-1]["seconds"] = 0.25
        report.validate(row)
        for field, value in (("select_s", 0), ("wall_s", row["select_s"])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                report.validate(dict(row, **{field: value}))
        row["runs"][-1]["seconds"] = -0.0001
        with self.assertRaises(ValueError):
            report.validate(row)

    def test_flake_requires_whole_quorum_batches(self):
        row = observation("flake4", "queue", 4)
        report.validate(row)
        # Three more executions form a second pre-audit batch.
        for index in range(6, 9):
            injected = (index + row["trial"]) % 5 == 0
            row["runs"].append(dict(set=row["labels"], seconds=0,
                                    injected=injected, **{"pass": not injected}))
        report.validate(dict(row, checks=6, total=9))
        with self.assertRaises(ValueError):
            report.validate(dict(row, checks=5, total=8, runs=row["runs"][:8]))
        with self.assertRaises(ValueError):
            report.validate(dict(row, checks=6, total=9, ok=False))
