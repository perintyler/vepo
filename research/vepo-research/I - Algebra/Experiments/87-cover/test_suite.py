"""Concrete complete comparisons for private token contents."""

import unittest
from itertools import combinations

from suite import equality_suite


class SuiteTests(unittest.TestCase):
    def test_lengths(self):
        # Both extremes have equal lengths, but the slopes differ.
        p = [(0, 0, 1)]
        q = [(1, 0, 1)]
        self.assertEqual(equality_suite(p, q), (frozenset([0]),))
        self.assertEqual(equality_suite([(3,)], [(2,)]), (frozenset(),))
        self.assertEqual(equality_suite([], []), ())

    def test_split(self):
        p = [(i, 0, 1) for i in range(100)]
        q = [(i, 0, 1) for i in range(100)]
        self.assertEqual(equality_suite(p, q), (frozenset(range(100)),))
        r = [(None, 1, 2)]
        self.assertEqual(len(equality_suite(r, [(None, 1, 0), (None, 0, 2)])), 2)

    def test_graph(self):
        edges = list(combinations(range(4), 2))
        q = equality_suite([(u, 1, 1) for u, v in edges], [(v, 1, 1) for u, v in edges])
        self.assertGreaterEqual(len(q), 4)
        for u, v in edges:
            self.assertGreaterEqual(len({(u in s, v in s) for s in q}), 3)

    def test_linked(self):
        w = [('y', 1, 0), ('z', 0, 1), ('y', 0, 1), ('z', 1, 0)]
        a = [(2,)] + w
        b = [('x', 2, 0)] + w + [('x', 0, 2)]
        self.assertIn(frozenset('xyz'), equality_suite(a, b))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            equality_suite([(False,)], [])
        with self.assertRaises(ValueError):
            equality_suite([(0, -1, 1)], [])
