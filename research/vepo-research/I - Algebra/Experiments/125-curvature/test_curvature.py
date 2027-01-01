import unittest
from itertools import product

from curvature import convex, pinned_split


class GapTests(unittest.TestCase):
    def test_domains(self):
        z = convex([[0, 2, 0], [0, 2, 0]], [(0, 1, [0, 1, 4])])
        self.assertEqual(z.domains, ((0, 2), (0, 2)))
        self.assertEqual(z.volume, 1)
        self.assertFalse(z.optimal((0, 2)))
        self.assertTrue(z.optimal((2, 2)))

    def test_prices(self):
        z = convex([[1, 1, 1]]*2, [(0, 1, [2, -1, -3]), (1, 1, [3, 4, 6])])
        self.assertEqual(z.cost, 2)
        self.assertEqual(z.least, ((0,), (2,)))
        self.assertEqual(convex([], []).volume, 1)
        self.assertIsNone(convex([[1], [2]], [], [(0, 0, 1, 1)]))

    def test_rejection(self):
        for g in [[0, 1, 1], [2], [0, 2, 3]]:
            with self.assertRaises(ValueError):
                convex([[0]*3]*2, [(0, 1, g)])

    def test_split(self):
        n, pins, pairs, offset = pinned_split(2, [(0, 1)])
        costs = [sum(x[i] != x[j] for i, j in pairs)
                 for x in product(range(3), repeat=n)
                 if all(x[k] == v for k, v in pins.items())
                 and all(x[i] <= x[j] for i, j in pairs)]
        self.assertEqual(min(costs), offset-1)
