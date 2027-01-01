import math
import unittest
from collections import UserDict
from decimal import Decimal, localcontext
from fractions import Fraction

import bench_guard


class BenchGuardBoundaryTests(unittest.TestCase):
    def test_missing_start_and_busy_end_are_reported_independently(self):
        reasons = bench_guard.judge(None, {"loadavg": [3.25]}, 4, 1, 0.5)
        self.assertEqual(len(reasons), 2)
        self.assertIn("start", reasons[0])
        self.assertEqual(
            reasons[1],
            "load 3.25 at end is above 3.0 (0.5 x 4 cores + 1 for the harness itself)",
        )

    def test_non_list_sequence_and_non_real_first_value_are_rejected(self):
        start = {"loadavg": [0]}
        for loads in (range(1), (), (True,), (0j,), (float("-inf"),), (Decimal("sNaN"),)):
            with self.subTest(loads=loads):
                reasons = bench_guard.judge(start, {"loadavg": loads}, 4, 1, 0.5)
                self.assertEqual(len(reasons), 1)
                self.assertIn("end", reasons[0])

    def test_first_load_can_be_rational_and_later_entries_are_ignored(self):
        start = UserDict(loadavg=(Fraction(2, 3), object()))
        end = UserDict(loadavg=[Fraction(5, 6), float("nan")])
        self.assertEqual(
            bench_guard.judge(start, end, 2, Fraction(1, 6), Fraction(1, 3)), []
        )
        end["loadavg"][0] += Fraction(1, 10**30)
        reasons = bench_guard.judge(start, end, 2, Fraction(1, 6), Fraction(1, 3))
        self.assertEqual(len(reasons), 1)
        self.assertIn("end", reasons[0])

    def test_comparison_uses_unrounded_load(self):
        start = {"loadavg": [math.nextafter(2.0, math.inf)]}
        self.assertEqual(
            bench_guard.judge(start, None, 4, 0, 0.5),
            ["load 2.00 at start is above 2.0 (0.5 x 4 cores)"],
        )

    def test_invalid_harness_load_does_not_hide_busy_start(self):
        start = {"loadavg": [2.25]}
        end = {"loadavg": [0]}
        for own_load in (True, "1", float("-inf")):
            with self.subTest(own_load=own_load):
                reasons = bench_guard.judge(start, end, 4, own_load, 0.5)
                self.assertEqual(len(reasons), 2)
                self.assertIn("load 2.25 at start is above 2.0 (0.5 x 4 cores)", reasons)

    def test_float_conversion_overflow_in_start_limit(self):
        quiet = {"loadavg": [0]}
        reasons = bench_guard.judge(quiet, quiet, 10**400, 0, 0.5)
        self.assertEqual(len(reasons), 2)
        self.assertIn("start", reasons[0])
        self.assertIn("end", reasons[1])

    def test_trapped_decimal_overflow_affects_only_end_limit(self):
        start = {"loadavg": [Decimal("9")]}
        end = {"loadavg": [Decimal("0")]}
        with localcontext() as context:
            context.Emax = 2
            fraction = Decimal("9e2")
            own_load = Decimal("9e2")
            self.assertEqual(bench_guard.judge(start, None, 1, own_load, fraction), [])
            reasons = bench_guard.judge(start, end, 1, own_load, fraction)
        self.assertEqual(len(reasons), 1)
        self.assertIn("end", reasons[0])
