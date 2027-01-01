import math
import unittest
from decimal import Decimal
from fractions import Fraction

from bench_guard import judge


def reading(load):
    return {"loadavg": [load]}


class BenchmarkLoadRegressionTests(unittest.TestCase):
    def test_end_allowance_does_not_apply_at_start(self):
        start = reading(math.nextafter(2.0, math.inf))
        end = reading(3.0)
        self.assertEqual(len(judge(start, end, 4, 1, 0.5)), 1)
        self.assertEqual(judge(reading(2.0), end, 4, 1, 0.5), [])

    def test_zero_limit_is_valid_and_does_not_disable_comparison(self):
        self.assertEqual(judge(reading(0), reading(-0.0), 4, 0, 0), [])
        above_zero = reading(math.nextafter(0.0, math.inf))
        self.assertEqual(len(judge(above_zero, above_zero, 4, 0, 0)), 2)
        self.assertEqual(len(judge(above_zero, reading(1), 4, 1, 0)), 1)

    def test_rational_threshold_can_distinguish_values_with_equal_floats(self):
        fraction = Fraction(1, 3)
        limit = 3 * fraction
        increment = Fraction(1, 2**80)
        self.assertEqual(judge(reading(limit), reading(limit + fraction),
                               3, fraction, fraction), [])
        self.assertEqual(len(judge(reading(limit + increment),
                                   reading(limit + fraction + increment),
                                   3, fraction, fraction)), 2)

    def test_uncomputable_end_limit_does_not_mask_excessive_start(self):
        # A Decimal threshold cannot be added to a float allowance.
        self.assertEqual(judge(reading(2), None, 4, 0.5, Decimal("0.5")), [])
        self.assertEqual(len(judge(reading(2), reading(0),
                                   4, 0.5, Decimal("0.5"))), 1)
        self.assertEqual(len(judge(reading(3), reading(0),
                                   4, 0.5, Decimal("0.5"))), 2)
