from fractions import Fraction
import unittest

from probe_curve import forecast


class ForecastTests(unittest.TestCase):
    def test_labels_and_rebound(self):
        f = forecast(((3, 5), (1, 2, 1)))
        self.assertEqual(f.order, ((0, 1), (1, 1), (1, 0)))
        self.assertEqual(f.last, (0, 2))
        self.assertEqual(f.success, tuple(Fraction(x, 32) for x in (10, 16, 24, 32)))
        self.assertFalse(f.log_concave)
        self.assertLess(f.success[2], Fraction(26, 32))
        self.assertGreaterEqual(f.upper[2], Fraction(26, 32))

    def test_uniform(self):
        f = forecast(((1, 1, 1), (2, 2, 2)))
        self.assertEqual(f.success, tuple(Fraction(x, 9) for x in (1, 2, 4, 7, 9)))
        self.assertEqual(f.upper, f.success)
        self.assertTrue(f.log_concave)

    def test_fixed(self):
        f = forecast(((11,), (8,)))
        self.assertEqual((f.order, f.last), ((), (0, 0)))
        self.assertEqual(f.success, (1,))
        self.assertEqual(f.upper, (1,))

    def test_exact_ratios(self):
        x = 10**40
        f = forecast(((x, x - 1), (x + 1, x)))
        self.assertEqual(f.order, ((1, 0), (0, 0)))
        self.assertEqual(f.success[1], Fraction(x, 2 * x - 1))

    def test_scale_invariance(self):
        self.assertEqual(forecast(((7, 3, 2), (4, 1, 1))),
                         forecast(((21, 9, 6), (20, 5, 5))))

    def test_invalid(self):
        for w in (None, (), [], ([],), ((),), ((True,),), ((0,),),
                  ((1, -1),), ((1.0,),), ((Fraction(3),),)):
            with self.subTest(w=w), self.assertRaises(ValueError):
                forecast(w)
