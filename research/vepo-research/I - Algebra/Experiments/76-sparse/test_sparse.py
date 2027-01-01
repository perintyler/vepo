"""Sparse two-row optimization and complementary lower bounds."""

import unittest

from linked import linked_difference
from sparse import SparsePair, linked_bound


class SparseTests(unittest.TestCase):
    def test_reconstruct(self):
        pair = SparsePair('axxxxz', 'bxxxxy', header=1)
        self.assertEqual(pair.twice(), 22)
        self.assertIsNone(linked_difference(pair.stages(42), [(42, 'axxxxz', 'bxxxxy')]))

    def test_weighted(self):
        pair = SparsePair(['aa', 'b'], ['aa', 'cc'], token_cost=len)
        self.assertEqual(pair.twice(), 14)
        self.assertEqual(pair.twice(1, 1, 1), 6)

    def test_empty(self):
        self.assertEqual(SparsePair('', '').stages(None), ())
        self.assertEqual(SparsePair('a', '').twice(), 4)
        self.assertEqual(SparsePair('a', '').twice(1, 0), 0)

    def test_projection(self):
        pair = SparsePair('abcd', 'abcd', projection=True)
        self.assertEqual(pair.twice(), 0)
        self.assertEqual(pair.twice(3, 4, 1), 1)

    def test_price(self):
        plan = [(x, 'a', 'b') for x in range(10)]
        self.assertEqual(linked_bound(plan, 5), 70)
        self.assertEqual(linked_bound(plan, 5, discount=0), 25)
        hidden = [(0, 'a', ''), (0, '', 'a')]
        self.assertEqual(linked_bound(hidden, 1), 2)

    def test_validation(self):
        with self.assertRaises(OverflowError):
            SparsePair('aa', 'aa', max_matches=3)
        with self.assertRaises(ValueError):
            SparsePair('a', 'a', discount=2)
        with self.assertRaises(ValueError):
            linked_bound([], enabled=[1])
