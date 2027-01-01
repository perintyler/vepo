import unittest
from collections import UserDict
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction

from bench_guard import judge, refuse_noisy


class BenchGuardBoundaryTests(unittest.TestCase):
    def test_rational_limits_keep_precision_and_read_only_the_first_load(self):
        fraction = Fraction(1, 3)
        own_load = Fraction(1, 7)
        start_limit = 2 * fraction
        end_limit = start_limit + own_load
        step = Fraction(1, 10**30)
        start = UserDict({"loadavg": [start_limit, Decimal("sNaN")]})
        end = UserDict({"loadavg": (end_limit, object())})

        self.assertEqual(judge(start, end, 2, own_load, fraction), [])
        for when, snapshot, limit in (("start", start, start_limit), ("end", end, end_limit)):
            with self.subTest(when=when):
                original = snapshot["loadavg"]
                snapshot["loadavg"] = [limit + step]
                reasons = judge(start, end, 2, own_load, fraction)
                self.assertEqual(len(reasons), 1)
                self.assertIn(when, reasons[0])
                snapshot["loadavg"] = original

    def test_signaling_nan_loads_produce_reasons_under_decimal_traps(self):
        with localcontext() as ctx:
            ctx.traps[InvalidOperation] = True
            reasons = judge({"loadavg": [Decimal("sNaN")]},
                            {"loadavg": (Decimal("-Infinity"),)}, 4, 0, 1)
        self.assertEqual(len(reasons), 2)
        self.assertTrue(any("start" in reason for reason in reasons))
        self.assertTrue(any("end" in reason for reason in reasons))

    def test_invalid_harness_load_does_not_prevent_judging_start(self):
        reasons = judge({"loadavg": [3]}, None, 4, Decimal("sNaN"), Fraction(1, 2))
        self.assertEqual(len(reasons), 2)
        self.assertTrue(any("start" in reason for reason in reasons))

    def test_float_limit_overflow_does_not_prevent_reporting_invalid_samples(self):
        reasons = judge({"loadavg": [0]}, {"loadavg": ("0",)}, 2, 0, 1e308)
        self.assertEqual(len(reasons), 3)
        self.assertEqual(sum("start" in reason for reason in reasons), 1)
        self.assertEqual(sum("end" in reason for reason in reasons), 2)

    def test_large_finite_fraction_yields_a_reason_when_load_exceeds_it(self):
        limit = Fraction(10**401, 3)
        self.assertEqual(judge({"loadavg": [limit]}, None, 1, 0, limit), [])
        reasons = judge({"loadavg": [limit + 1]}, None, 1, 0, limit)
        self.assertEqual(len(reasons), 1)
        self.assertIn("start", reasons[0])

    def test_allow_override_applies_to_reasons_from_an_invalid_measurement(self):
        reasons = judge({"loadavg": (False,)}, None, 4, 0, 1)
        self.assertEqual(len(reasons), 1)
        noisy = {"load": {"noisy": True, "noisy_reasons": reasons}}
        self.assertIsNone(refuse_noisy(noisy, "example", allow=True))
        self.assertIsInstance(refuse_noisy(noisy, "example"), str)
        self.assertIsNone(refuse_noisy({"elapsed_s": 1}, "example"))
