"""Offline regression tests for benchmark load judgments."""

from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
import unittest

import bench_guard


class LoadJudgmentTests(unittest.TestCase):
    def test_only_first_entry_counts_even_when_later_entry_is_valid(self):
        valid = {"loadavg": (0, float("inf"))}
        invalid = (
            [],
            {"loadavg": ()},
            {"loadavg": range(1)},
            {"loadavg": [object(), 0]},
            {"loadavg": (complex(0), 0)},
            {"loadavg": [float("-inf"), 0]},
        )
        self.assertEqual(bench_guard.judge(valid, valid, 4, 0, 0), [])
        for snapshot in invalid:
            with self.subTest(snapshot=snapshot):
                start_reasons = bench_guard.judge(snapshot, valid, 4, 0, 0)
                end_reasons = bench_guard.judge(valid, snapshot, 4, 0, 0)
                self.assertEqual(len(start_reasons), 1)
                self.assertEqual(len(end_reasons), 1)
                self.assertIn("start", start_reasons[0])
                self.assertIn("end", end_reasons[0])

    def test_signaling_decimal_is_invalid_even_with_traps_enabled(self):
        snap = {"loadavg": [Decimal("sNaN")]}
        with localcontext() as context:
            context.traps[InvalidOperation] = True
            reasons = bench_guard.judge(snap, snap, 2, 0, 1)
        self.assertEqual(len(reasons), 2)
        self.assertIn("start", reasons[0])
        self.assertIn("end", reasons[1])

    def test_rational_thresholds_keep_precision(self):
        base = 2**53
        start = {"loadavg": [base]}
        end = {"loadavg": [base + 1]}
        fraction = Fraction(base, 3)
        self.assertEqual(bench_guard.judge(start, end, 3, 1, fraction), [])
        reasons = bench_guard.judge(end, {"loadavg": [base + 2]}, 3, 1, fraction)
        self.assertEqual(len(reasons), 2)
        self.assertIn("start", reasons[0])
        self.assertIn("end", reasons[1])

    def test_invalid_harness_load_does_not_hide_supplied_measurements(self):
        start = {"loadavg": [3]}
        start_reason = "load 3.00 at start is above 2.0 (0.5 x 4 cores)"
        for own_load in (None, 1j, float("inf")):
            with self.subTest(own_load=own_load):
                without_end = bench_guard.judge(start, None, 4, own_load, 0.5)
                with_bad_end = bench_guard.judge(start, {}, 4, own_load, 0.5)
                self.assertEqual(len(without_end), 2)
                self.assertIn(start_reason, without_end)
                self.assertEqual(len(with_bad_end), 3)
                for reason in without_end:
                    self.assertIn(reason, with_bad_end)
                self.assertTrue(any("end" in reason for reason in with_bad_end))

    def test_threshold_overflow_raised_during_integer_to_float_conversion(self):
        quiet = {"loadavg": [0]}
        reasons = bench_guard.judge(quiet, None, 10**400, 0, 0.5)
        self.assertEqual(len(reasons), 1)
        self.assertIn("start", reasons[0])
