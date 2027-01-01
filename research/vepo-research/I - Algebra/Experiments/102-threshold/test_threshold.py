from math import inf
import unittest

from threshold import Threshold


class ThresholdTests(unittest.TestCase):
    def test_transfer(self):
        g = Threshold([0, 1, 1, 1, 1, 0], [(0, 1), (2, 3), (2, 4)], 2)
        self.assertEqual(g.fixed([0]), 2)
        self.assertEqual(g.fixed([3, 4]), 1)
        self.assertEqual(g.fixed([0, 3, 4]), 0)
        self.assertEqual(g.locations([0, 3, 4]), {1, 2, 5})
        self.assertEqual(g.leave([0, 3, 4], 5, (0, 1)), 1)

    def test_cuts(self):
        g = Threshold([1, 2, 1], [(0, 1)], 2)
        self.assertEqual(g.at([0], 2), {1, 2})
        self.assertEqual(g.at([0], inf), {1})
        self.assertEqual(g.fixed([]), 3)
        with self.assertRaises(ValueError):
            g.at([0], 0)

    def test_empty(self):
        g = Threshold([], [], 0)
        self.assertEqual(g.fixed([]), 0)
        self.assertEqual(g.locations([]), set())

    def test_boolean_lattice(self):
        g = Threshold([0, 1, 2]*2, [(0, 4), (1, 5)], 2)
        for bits in range(8):
            self.assertEqual(g.fixed(i for i in range(3) if bits>>i&1), 7 ^ bits)
