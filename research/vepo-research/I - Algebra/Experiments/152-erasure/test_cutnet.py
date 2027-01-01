from itertools import product
import unittest
from cutnet import cuts, reconstruct, check


class CutNet(unittest.TestCase):
    def test_cycle(self):
        e = [(0, 1), (0, 3), (1, 2), (2, 3), (3, 4), (4, 5), (4, 5)]
        self.assertEqual(reconstruct(6, cuts(6, e, 3), 3)[1], tuple(e))

    def test_obstruction(self):
        a = list(product([0, 1, 2], [3, 4, 5]))
        b = list(product([0, 3, 2], [1, 4, 5]))
        self.assertEqual(cuts(6, a, 4), cuts(6, b, 4))
        self.assertNotEqual(cuts(6, a, 5), cuts(6, b, 5))

    def test_parallel(self):
        self.assertIsNone(check(2, ['x', ''], [(0, 0, 1), (1, 0, 1)], 2))
        self.assertEqual(check(2, ['x', 'x'], [(0, 0, 1), (1, 0, 1)], 2), (0, 0))
