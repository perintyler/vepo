from fractions import Fraction
from unittest import TestCase

from quota import balanced_omission, resolve, strategy


class QuotaTests(TestCase):
    def test_single_missing(self):
        for q in range(1, 5):
            s = strategy(4, 4, q)
            self.assertEqual(s.regret, Fraction([1, 3, 3, 1][q-1], 16))
            self.assertEqual(s.switch_after, 0)
            self.assertEqual(s.switch_probability, Fraction(1, 2))
            self.assertFalse(s.ordinary_first)

    def test_nonconstant_switch(self):
        low = strategy(4, 0b1010, 2)
        high = strategy(4, 0b1010, 3)
        self.assertEqual((low.switch_after, high.switch_after), (0, 1))
        for s in (low, high):
            self.assertEqual(s.regret, Fraction(5, 24))
            self.assertEqual(s.switch_probability, Fraction(1, 6))
            self.assertFalse(s.ordinary_first)

    def test_balanced_noncontiguous(self):
        s = strategy(5, 0b10101, 3)
        self.assertEqual(s.regret, Fraction(1, 4))
        self.assertTrue(s.ordinary_first)
        self.assertIsNone(s.switch_after)
        choices = [balanced_omission(5, 21, 3, a) for a in (0, 2, 8, 10)]
        self.assertEqual(choices, [1, 16, 4, 1])

    def test_no_certificate(self):
        # Special adaptivity can still succeed in this composite case.
        self.assertFalse(strategy(7, 15, 4).ordinary_first)
        with self.assertRaises(ValueError):
            balanced_omission(7, 15, 4, 0)

    def test_resolve(self):
        self.assertTrue(resolve(4, 2, 1, 6))
        self.assertFalse(resolve(4, 2, 1, 0))
        self.assertIsNone(resolve(4, 2, 1, 4))
        with self.assertRaises(ValueError):
            resolve(4, 2, 1, 1)

    def test_limits(self):
        self.assertEqual(strategy(4096, 1, 4096).regret, Fraction(1, 1 << 4096))
        full = (1 << 4096) - 1
        self.assertEqual(strategy(4096, full ^ 1, 1).switch_probability,
                         Fraction(1, 4096))
        self.assertTrue(strategy(4095, 3, 2048).ordinary_first)
        self.assertIn(balanced_omission(4095, 3, 2048, (full >> 1) ^ 3), (1, 2))

    def test_validation(self):
        for args in [(1, 1, 1), (4097, 1, 1), (2, 0, 1), (2, 3, 1),
                     (2, True, 1), (2, 4, 1), (2, -1, 1), (2, 1, 0),
                     (2, 1, 3), (2, 1, True)]:
            with self.assertRaises(ValueError):
                strategy(*args)
        for active in (True, 1, 32, -1):
            with self.assertRaises(ValueError):
                balanced_omission(5, 21, 3, active)
