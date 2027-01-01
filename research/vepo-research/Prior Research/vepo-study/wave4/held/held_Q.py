"""Held-out validation tests using synthetic ledger rows and in-memory files."""

import json
import unittest
from unittest.mock import Mock

import queue_report


NONFINITE = (float("nan"), float("inf"), -float("inf"))
NONNUMBERS = (False, True, "1", None, [], {})


def ledger_row(case="clean4", method="queue", trial=0):
    labels = queue_report.CASES[case]
    flake = case == "flake4"
    total = 6 if flake else 2
    runs = []
    for index in range(total):
        injected = flake and (index + trial) % 5 == 0
        run = {"set": labels, "pass": not injected, "seconds": 0}
        if flake:
            run["injected"] = injected
        runs.append(run)
    return {
        "case": case, "method": method, "trial": trial, "labels": labels,
        "selected": labels, "accepted": labels, "strict_exit": 0, "ok": True,
        "checks": total - (3 if flake else 1), "total": total,
        "select_s": 1, "wall_s": 3, "runs": runs,
    }


def complete_ledger():
    return [
        ledger_row(case, method, trial)
        for case in queue_report.CASES
        for method in queue_report.METHODS
        for trial in range(3)
    ]


def load_rows(rows, noisy=False):
    root = Mock()
    payloads = {
        "load.json": json.dumps({"noisy": noisy}),
        "runs.jsonl": "\n".join(json.dumps(row) for row in rows),
    }
    root.__truediv__ = Mock(side_effect=lambda name: Mock(read_text=Mock(return_value=payloads[name])))
    return queue_report.load(root)


class HeldQueueValidation(unittest.TestCase):
    def assert_invalid_times(self, field, values):
        for value in values:
            with self.subTest(value=value):
                row = ledger_row()
                if field == "seconds":
                    row["runs"][1][field] = value
                else:
                    row[field] = value
                with self.assertRaises(ValueError):
                    queue_report.validate(row)

    def assert_invalid_row_values(self, field, values):
        for value in values:
            with self.subTest(value=value):
                row = ledger_row()
                row[field] = value
                with self.assertRaises(ValueError):
                    queue_report.validate(row)

    def test_select_time_rejects_nonfinite_values(self):
        self.assert_invalid_times("select_s", NONFINITE)

    def test_wall_time_rejects_nonfinite_values(self):
        self.assert_invalid_times("wall_s", NONFINITE)

    def test_run_time_rejects_nonfinite_values(self):
        self.assert_invalid_times("seconds", NONFINITE)

    def test_select_time_rejects_nonnumbers_including_bools(self):
        self.assert_invalid_times("select_s", NONNUMBERS)

    def test_wall_time_rejects_nonnumbers_including_bools(self):
        self.assert_invalid_times("wall_s", NONNUMBERS)

    def test_run_time_rejects_nonnumbers_including_bools(self):
        self.assert_invalid_times("seconds", NONNUMBERS)

    def test_checks_requires_integer(self):
        self.assert_invalid_row_values("checks", (1.0, *NONNUMBERS))

    def test_total_requires_integer(self):
        self.assert_invalid_row_values("total", (2.0, *NONNUMBERS))

    def test_present_trial_requires_nonnegative_integer(self):
        self.assert_invalid_row_values("trial", (-1, 0.0, *NONNUMBERS))

    def test_ok_requires_bool(self):
        self.assert_invalid_row_values("ok", (1, 1.0, 0, "true", None, [], {}))

    def test_present_injected_requires_bool_for_nonflake(self):
        for value in (1, 1.0, 0, "true", None, [], {}):
            with self.subTest(value=value):
                row = ledger_row()
                row["runs"][-1]["injected"] = value
                with self.assertRaises(ValueError):
                    queue_report.validate(row)

    def test_injected_requires_bool_even_when_equal_to_correct_flake_flag(self):
        for index, value in ((0, 1), (1, 0.0), (5, 1.0)):
            with self.subTest(index=index, value=value):
                row = ledger_row("flake4")
                row["runs"][index]["injected"] = value
                with self.assertRaises(ValueError):
                    queue_report.validate(row)

    def test_legacy_nonflake_row_without_trial_or_injected_is_valid(self):
        row = ledger_row()
        del row["trial"]
        queue_report.validate(row)
        row["runs"][-1]["injected"] = False
        queue_report.validate(row)

    def test_finite_float_and_huge_integer_seconds_are_valid(self):
        large = 10**400
        for select, wall, seconds in (
            (0.25, 1.5, 0.0), (large, large + 1, large), (1.5, large, 1.25),
        ):
            with self.subTest(select=select, wall=wall):
                row = ledger_row()
                row.update(select_s=select, wall_s=wall, trial=large)
                row["runs"][-1]["seconds"] = seconds
                queue_report.validate(json.loads(json.dumps(row)))

    def test_timing_ranges_still_apply(self):
        self.assert_invalid_times("select_s", (0, -0.25))
        self.assert_invalid_times("wall_s", (1, 0.5))
        self.assert_invalid_times("seconds", (-0.25,))

    def test_ordinary_charge_relationships_still_apply(self):
        self.assert_invalid_row_values("checks", (0, 2))
        self.assert_invalid_row_values("total", (1, 3))

    def test_flake_check_count_must_cover_a_full_quorum(self):
        row = ledger_row("flake4")
        row["runs"].append({"set": row["labels"], "pass": True, "seconds": 0, "injected": False})
        row.update(checks=4, total=7)
        with self.assertRaises(ValueError):
            queue_report.validate(row)

    def test_flake_schedule_and_audit_majority_still_apply(self):
        row = ledger_row("flake4", trial=2)
        queue_report.validate(row)
        row["ok"] = False
        with self.assertRaises(ValueError):
            queue_report.validate(row)
        row["ok"] = True
        row["runs"][0].update({"pass": False, "injected": True})
        with self.assertRaises(ValueError):
            queue_report.validate(row)

    def test_load_requires_trial_on_every_row(self):
        rows = complete_ledger()
        row = next(row for row in rows if row["case"] == "single4" and row["method"] == "drop")
        del row["trial"]
        with self.assertRaises(ValueError):
            load_rows(rows)

    def test_load_rejects_invalid_trial_keys_even_if_equal_to_valid_integers(self):
        for value in (False, 0.0, None, [], {}, "0", -1):
            with self.subTest(value=value):
                rows = complete_ledger()
                row = next(row for row in rows if row["case"] == "single4" and row["method"] == "drop")
                row["trial"] = value
                with self.assertRaises(ValueError):
                    load_rows(rows)

    def test_complete_ledger_loads_and_preserves_rendering(self):
        data, trials = load_rows(complete_ledger())
        self.assertEqual(trials, [0, 1, 2])
        self.assertEqual(len(data), len(queue_report.CASES) * len(queue_report.METHODS))
        report = queue_report.render(data, trials)
        self.assertTrue(report.startswith("# Queue benchmark tables\n\n3 rounds."))
        self.assertIn("| Current queue | 14 (14–14) | 21.00 (21.00–21.00) | 52 (52–52) | 0 |\n", report)
        self.assertIn(
            "| Queue + rescue | 3 (3–3) | 6 (6–6) | 1.00 (1.00–1.00) | 3.00 (3.00–3.00) | abcd | 3/3 | — |\n",
            report,
        )

    def test_load_preserves_duplicate_and_noise_rejection(self):
        rows = complete_ledger()
        with self.assertRaises(ValueError):
            load_rows([*rows, rows[-1]])
        with self.assertRaises(ValueError):
            load_rows(rows, noisy=True)


if __name__ == "__main__":
    unittest.main()
