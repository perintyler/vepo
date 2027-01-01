"""Ordered optimization, overlapping cuts and free literal headers."""

import unittest
from collections import Counter

from linked import linked_difference
from zones import optimize_zones


class ZoneTests(unittest.TestCase):
    def test_overlap(self):
        p = [(1, 'xa', 'ya'), (None, '', 'a'), (2, 'ab', 'ac')]
        q = optimize_zones(p, 0, extra=2)
        self.assertIsNone(linked_difference(p, q))
        self.assertEqual([g[0] for g in q if len(g) == 3], [1, None, 2])
        self.assertIn((('a', 'a'),), q)

    def test_shared(self):
        p = [(0, 'ab', 'ab'), (1, '', ''), (2, 'cd', 'cd')]
        self.assertEqual(optimize_zones(p, 2), ((tuple('abcd'),),))
        self.assertEqual(optimize_zones([]), ())

    def test_repeated(self):
        p = [(i, (0, i, 0), (1, i, 1)) for i in range(2, 14)]
        work = Counter()
        q = optimize_zones(p, 1, extra=1, token_cost=lambda t: 4, work=work)
        self.assertEqual([g[0] for g in q if len(g) == 3],
                         [i for i in range(2, 14) for _ in (0, 1)])
        self.assertEqual(work['matches'], 12)
        self.assertIsNone(linked_difference(p, q))

    def test_surcharge(self):
        p = [(0, 'xabx', 'yaby')]
        self.assertEqual(len(optimize_zones(p, 0, extra=1)), 3)
        self.assertEqual(len(optimize_zones(p, 0, extra=3)), 1)

    def test_invalid(self):
        p = [(0, 'a', 'a')]
        with self.assertRaises(OverflowError):
            optimize_zones(p, max_events=1)
        with self.assertRaises(ValueError):
            optimize_zones(p * 2)
        with self.assertRaises(ValueError):
            optimize_zones(p, -1)
        with self.assertRaises(ValueError):
            optimize_zones(p, token_cost=lambda _: 0)
