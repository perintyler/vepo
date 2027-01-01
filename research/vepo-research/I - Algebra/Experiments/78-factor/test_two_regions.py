"""Two independent regions may each benefit from repeated decisions."""

import unittest

from linked import linked_difference
from two_regions import optimize_two


class RegionTests(unittest.TestCase):
    def test_crossing(self):
        p = [(0, 'aa', 'b'), (1, 'ba', 'aab')]
        self.assertIsNone(linked_difference(p, optimize_two(*p)))

    def test_shift(self):
        p = [('q', 'xabc', 'yabc'), ('p', 'abcx', 'abcy')]
        q = optimize_two(*p, header=2)
        self.assertIsNone(linked_difference(p, q))
        self.assertEqual(len(q), 3)

    def test_repeated(self):
        p = [('x', 'axyza', 'bxyzb'), ('y', 'cxyzc', 'dxyzd')]
        q = optimize_two(*p, token_cost=lambda _: 4)
        self.assertIsNone(linked_difference(p, q))
        self.assertEqual([g[0] for g in q if len(g) == 3], ['x', 'x', 'y', 'y'])

    def test_empty(self):
        p = [('x', '', ''), ('y', '', 'abc')]
        self.assertIsNone(linked_difference(p, optimize_two(*p)))
        self.assertEqual(optimize_two((None, '', ''), (1, '', '')), ())

    def test_invalid(self):
        with self.assertRaises(ValueError):
            optimize_two((1, 'x', 'a'), (1, 'b', 'y'))
        with self.assertRaises(OverflowError):
            optimize_two((1, 'aaaa', 'aa'), (2, 'x', 'y'), max_matches=2)
