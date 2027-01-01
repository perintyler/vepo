"""Deterministic evidence for benchmark load validation."""

import sys
import unittest

import bench_guard


class BenchmarkLoadEvidence(unittest.TestCase):
    def test_reports_each_bad_snapshot(self):
        bad_snapshots = (
            {},
            {"loadavg": None},
            {"loadavg": []},
            {"loadavg": ()},
            {"loadavg": 2},
            {"loadavg": "2"},
            {"loadavg": {0: 2}},
            {"loadavg": ["2", 0]},
            {"loadavg": [None]},
            {"loadavg": [True]},
            {"loadavg": [-1]},
            {"loadavg": [float("nan")]},
            {"loadavg": [float("inf")]},
            {"loadavg": [-float("inf")]},
            5,
        )
        for snap in bad_snapshots:
            with self.subTest(snap=snap):
                start, end = bench_guard.judge(snap, snap, 10, 1, 0.5)
                self.assertIn("load", start)
                self.assertIn("start", start)
                self.assertIn("load", end)
                self.assertIn("end", end)

    def test_optional_end_and_only_first_entry(self):
        self.assertEqual(bench_guard.judge({"loadavg": [5, False]}, None, 10, 1, 0.5), [])
        self.assertEqual(
            bench_guard.judge({"loadavg": [5]}, {"loadavg": (6, object())}, 10, 1, 0.5),
            [],
        )

    def test_threshold_reasons_are_unchanged(self):
        self.assertEqual(
            bench_guard.judge({"loadavg": [5.25]}, {"loadavg": [6.5]}, 10, 1, 0.5),
            [
                "load 5.25 at start is above 5.0 (0.5 x 10 cores)",
                "load 6.50 at end is above 6.0 (0.5 x 10 cores + 1 for the harness itself)",
            ],
        )

    def test_invalid_limit_inputs(self):
        quiet = {"loadavg": [0]}
        cases = {
            "cpus": (True, 1.0, 0, -1, "2"),
            "own_load": (False, -1, "1", float("nan"), float("inf")),
            "fraction": (False, -1, "0.5", float("nan"), float("inf")),
        }
        for parameter, values in cases.items():
            for value in values:
                with self.subTest(parameter=parameter, value=value):
                    parameters = {"cpus": 10, "own_load": 1, "fraction": 0.5}
                    parameters[parameter] = value
                    reasons = bench_guard.judge(quiet, None, **parameters)
                    self.assertEqual(len(reasons), 1)
                    self.assertIn(parameter, reasons[0])

    def test_reports_missing_snapshots_even_with_invalid_limits(self):
        reasons = bench_guard.judge({}, {}, 0, 1, 0.5)
        for item in ("cpus", "start", "end"):
            self.assertTrue(any(item in reason for reason in reasons), reasons)

    def test_reports_overflowed_limits(self):
        quiet = {"loadavg": [0]}
        most = sys.float_info.max
        for cpus, own_load, fraction in ((2, 0, most), (1, most, most), (10**400, 0, 0.5)):
            with self.subTest(cpus=cpus, own_load=own_load, fraction=fraction):
                reasons = bench_guard.judge(quiet, quiet, cpus, own_load, fraction)
                self.assertEqual(len(reasons), 1)
                self.assertIn("overflow", reasons[0])

    def test_large_integer_load_can_be_judged(self):
        load = 10**400
        (reason,) = bench_guard.judge({"loadavg": [load]}, None, 10, 1, 0.5)
        self.assertIn("at start is above 5.0", reason)

    def test_refusal_keeps_allow_and_old_records(self):
        reasons = bench_guard.judge({}, None, 10, 1, 0.5)
        noisy = {"load": {"noisy": bool(reasons), "noisy_reasons": reasons}}
        self.assertIn(reasons[0], bench_guard.refuse_noisy(noisy, "sample"))
        self.assertIsNone(bench_guard.refuse_noisy(noisy, "sample", allow=True))
        self.assertIsNone(bench_guard.refuse_noisy({}, "sample"))


if __name__ == "__main__":
    unittest.main()
