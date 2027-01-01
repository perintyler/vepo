import unittest
from fractions import Fraction as F
from itertools import product
from math import comb

from grid_filters import design


class GridFilterTests(unittest.TestCase):
    def test_full(self):
        for d in (1, 2, 6, 13):
            f = design(d, "full")
            self.assertEqual(f.bias, F(1, 3**d))
            self.assertEqual(f.norm, 1)
            self.assertEqual(f.pair_second, F(16, 9)**d)
            self.assertEqual(f.kernel, tuple((-1)**(d-h)*F(4, 3)**d for h in range(d+1)))

    def test_cutoff(self):
        for d, cap in ((1, 2), (2, 3), (8, 5), (32, 124), (64, 14109)):
            f = design(d, "window")
            self.assertLessEqual(f.bias, F(2, 3**d))
            self.assertEqual(f.norm, 1)
            self.assertEqual(f.draws, cap)
            self.assertLessEqual(f.second_bound(f.draws), 5)

    def test_signed(self):
        for d in (1, 5, 6, 7, 12, 24, 66):
            f = design(d, "signed")
            self.assertGreaterEqual(f.norm, 1)
            self.assertEqual(sum(7**h * comb(d, h) * x
                                 for h, x in enumerate(f.kernel)), 8**d)
            if d == 6:
                self.assertEqual(f.bias, F(150, 15*16*200))
            if d < 6:
                self.assertEqual(f.kernel, design(d, "full").kernel)

    def test_iid_indices(self):
        f = design(1, "window")
        for y in product((False, True), repeat=8):
            s = sum(f.score((i, j), {i: y[i], j: y[j]})
                    for i, j in product(range(8), repeat=2))
            self.assertEqual(s, (2*sum(y)-8)**2)

    def test_sample(self):
        f = design(2, "window")
        choices = iter((0, 0, 9))
        calls = []

        def inspect(pos):
            calls.append(pos)
            return {i: bool(i) for i in pos}

        positions, labels, value = f.sample(inspect, cap=3, draw=lambda _: next(choices))
        self.assertEqual(calls, [(0, 9)])
        self.assertEqual(value, (f.kernel[0] - 2*f.kernel[2])/3)
        self.assertEqual(value, f.score(positions, labels))
        with self.assertRaises(ValueError):
            f.sample(inspect, cap=2, draw=lambda _: self.fail())
        with self.assertRaises(ValueError):
            f.score(positions, {0: False})
        with self.assertRaises(ValueError):
            f.sample(inspect, cap=3, draw=lambda n: n)
        with self.assertRaises(ValueError):
            design(1, "bad")
