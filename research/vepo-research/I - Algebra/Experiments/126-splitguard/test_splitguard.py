import unittest

from curvature import pinned_split
from splitguard import splitguard


class SplitTests(unittest.TestCase):
    def test_triangle(self):
        n, pins, edges, offset = pinned_split(3, [(0, 1), (1, 2), (0, 2)])
        rows = [[100*(i in pins and pins[i] != k) for k in range(3)]
                for i in range(n)]
        z = splitguard(rows, [(i, j, 1) for i, j in edges])
        self.assertEqual(z.price, offset-2)
        self.assertLessEqual(z.root_bound, z.price)

    def test_far_gap(self):
        z = splitguard([[-3, 0, 1, 2], [2, 1, 0, -3]], [(0, 1, 2)])
        self.assertEqual((z.price, z.phases), (-4, (0, 3)))

    def test_root_gap(self):
        z = splitguard([[0, 5, 9, 9], [5, 0, 9, 9]], [(0, 1, 2)])
        self.assertEqual((z.price, z.root_bound), (2, 0))
        self.assertGreater(z.visits, 1)
        self.assertEqual(splitguard([], []).price, 0)

    def test_constraints(self):
        with self.assertRaises(ValueError):
            splitguard([[1, 2]], [])
        with self.assertRaises(ValueError):
            splitguard([[0]*3]*2, [(0, 1, -1)])
        with self.assertRaises(ValueError):
            splitguard([[0]*3]*2, [(1, 0, 1)])
        with self.assertRaises(OverflowError):
            splitguard([[0]*3], [], 0)
