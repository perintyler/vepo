import unittest
from decimal import Decimal, Overflow, localcontext
from fractions import Fraction

import bench_guard


class JudgeBoundaryTests(unittest.TestCase):
    def test_no_own_load_is_applied_to_a_zero_start_limit(self):
        zero = {"loadavg": [0, None]}
        positive = {"loadavg": (0.01, float("inf"))}
        self.assertEqual(bench_guard.judge(zero, zero, 3, 0, 0), [])
        self.assertEqual(
            bench_guard.judge(positive, positive, 3, 1, 0),
            ["load 0.01 at start is above 0.0 (0 x 3 cores)"],
        )
        self.assertEqual(len(bench_guard.judge(zero, positive, 3, 0, 0)), 1)

    def test_exact_fraction_threshold_is_not_rounded(self):
        start = {"loadavg": (Fraction(1, 3), -1)}
        end = {"loadavg": (Fraction(1, 2), "unused")}
        args = (7, Fraction(1, 6), Fraction(1, 21))
        self.assertEqual(bench_guard.judge(start, end, *args), [])
        just_over = Fraction(1, 2) + Fraction(1, 10**30)
        reasons = bench_guard.judge(start, {"loadavg": [just_over]}, *args)
        self.assertEqual(len(reasons), 1)
        self.assertIn("end", reasons[0].lower())

    def test_large_integer_cpu_count_can_fail_float_arithmetic(self):
        quiet = {"loadavg": [0]}
        cpus = 10**400
        self.assertEqual(bench_guard.judge(quiet, None, cpus, 0, 1), [])
        reasons = bench_guard.judge(quiet, None, cpus, 0, 0.5)
        self.assertEqual(len(reasons), 1)
        self.assertIn("start", reasons[0].lower())

    def test_decimal_overflow_at_end_preserves_start_reason(self):
        with localcontext() as ctx:
            ctx.Emax = 2
            ctx.traps[Overflow] = True
            reasons = bench_guard.judge(
                {"loadavg": [800]}, {"loadavg": [0]}, 1, Decimal(600), Decimal(600),
            )
        self.assertEqual(len(reasons), 2)
        self.assertTrue(any("start" in reason.lower() for reason in reasons))
        self.assertTrue(any("end" in reason.lower() for reason in reasons))

    def test_invalid_limits_do_not_hide_either_invalid_snapshot(self):
        reasons = bench_guard.judge([], {"loadavg": ()}, 0, 0, 1)
        self.assertGreaterEqual(len(reasons), 3)
        self.assertTrue(any("start" in reason.lower() for reason in reasons))
        self.assertTrue(any("end" in reason.lower() for reason in reasons))
