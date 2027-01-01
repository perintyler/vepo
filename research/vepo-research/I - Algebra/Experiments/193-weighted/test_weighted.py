import unittest

from weighted import collapse, floor


class Weighted(unittest.TestCase):
    def test_twin_relaxation(self):
        # All vertices can share a color at equal scalar prices.
        # They have to split for two registers of capacity three.
        self.assertEqual(collapse([0]*4), ((0,), (4,)))
        self.assertEqual(floor([0]*4, (1, 1), 2), (6, 1))

    def test_complete(self):
        g = [14, 13, 11, 7]
        self.assertEqual(floor(g, (1, 1, 5), 4)[0], 13)
        self.assertEqual(floor(g, (1, 1, 5), 0)[0], 11)
        self.assertRaises(OverflowError, floor, g, (1, 1, 5), 3, 30)

    def test_empty(self):
        self.assertEqual(floor([], (2, 3), 0), (5, 0))
        self.assertRaises(ValueError, floor, [], (-1, 1), 0)
        self.assertRaises(ValueError, floor, [2, 0], (1, 1), 1)
