import unittest

from winners import solve, mask, winners


class Winners(unittest.TestCase):
    def test_covered(self):
        top, d = ((0, 0, 0),), ((0, 1, 2),)
        self.assertEqual(mask(top).bit_count(), 5)
        self.assertEqual(mask(d).bit_count(), 1)
        self.assertEqual(list(winners({top: (0,), d: (0,)})), [top])
        self.assertEqual(list(winners({top: (1,), d: (0,)})), [d, top])

    def test_pair(self):
        self.assertEqual(solve(2, ['a', 'b', 'a'], [[(0, 1, v)] for v in (5, 1, 7)])[0], 8)
        self.assertIsNone(solve(3, ['x'], [[(0, 1, 0)]]))
