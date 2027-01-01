import unittest
from fractions import Fraction as F
from itertools import product

from split_tests import make_split_test, split_capacity


class SplitTests(unittest.TestCase):
    def test_order(self):
        h = F(1, 20)
        self.assertEqual(split_capacity((3, 1), h, h/12), 8)
        self.assertEqual(split_capacity((1, 3), h, h/12), 7)
        self.assertEqual(split_capacity((1, 0, 3), h, h/12), 7)
        self.assertEqual(split_capacity((), h, h/12), 1)
        self.assertEqual(split_capacity((3, 3), h, h/12), 10)

    def test_threshold(self):
        h = F(1, 100)
        self.assertEqual(split_capacity((10,), h, h/4), 1)
        self.assertEqual(split_capacity((10,), h, h/4 - F(1, 10**20)), 11)
        self.assertEqual(split_capacity((10,), h, h/8), 11)
        self.assertEqual(split_capacity((10,), h, h/8 - F(1, 10**20)), 16)

    def test_large_implicit_catalog(self):
        n = 2**128
        h, delta = F(1, 8*n), F(1, 1024*n*n)
        for rounds, width in enumerate((21, 4, 2), start=1):
            self.assertLess(split_capacity((width-1,) * rounds, h, delta), n)
            self.assertGreaterEqual(split_capacity((width,) * rounds, h, delta), n)
        self.assertEqual(split_capacity((n,), h, delta), 4*n)

    def test_menu_against_direct_channel_values(self):
        h = F(1, 8)
        centers = tuple((2*i+1)*h for i in range(4))
        delta = h/17
        for digits in product(range(3), repeat=4):
            if sum(digits) > 4:
                continue
            test = make_split_test(centers, digits, h, delta)
            self.assertEqual(len(test.actions), 1 + sum(z > 0 for z in digits))
            self.assertTrue(all(0 <= x <= 1 for row in test.actions for x in row))

            def value(posteriors):
                p = test.prior_one
                return sum(max(2*w*((1-p)*(1-x)*a + p*x*b) for a, b in test.actions)
                           for w, x in posteriors)

            half = F(1, 2)
            for x, digit in zip(centers, digits):
                original = ((half/2, x-h), (half/2, x+h), (half, 1-x))
                replacement = ((half, x), (half, 1-x))
                gap = value(original) - value(replacement)
                self.assertEqual(gap, digit * test.spacing)
                for e in (-delta, 0, delta):
                    self.assertEqual(test.decode(gap + e), digit)

    def test_invalid(self):
        h = F(1, 10)
        centers = (h, 3*h)
        test = make_split_test(centers, (0, 2), h, h/12)
        for bad in (test.spacing, -2*test.noise, 0.0):
            with self.assertRaises(ValueError):
                test.decode(bad)
        for digits in ((1, 2), (1,), (True, 0), (-1, 0), [0, 0]):
            with self.assertRaises(ValueError):
                make_split_test(centers, digits, h, h/12)
        for bad in ((), (0,), (1,), (h, 2*h), (3*h, h), (0.5,)):
            with self.assertRaises(ValueError):
                make_split_test(bad, (0,) * len(bad), h, h/12)
        for workers in ((-1,), (True,), (1.0,), [1]):
            with self.assertRaises(ValueError):
                split_capacity(workers, h, h/12)
        for radius, noise in ((0, h), (h, 0), (1, h), (h, -1), (0.1, h)):
            with self.assertRaises(ValueError):
                split_capacity((1,), radius, noise)
