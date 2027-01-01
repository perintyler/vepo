"""Optimal storage versus decision charges under exact named behavior."""

import unittest
from collections import Counter

from linked import linked_difference
from split import optimize_linked


class SplitTests(unittest.TestCase):
    def test_tradeoff(self):
        plan = [('q', 'a', 'b'), ('long',), ('q', 'b', 'a')]
        for strategy in ('both', 'edges', 'complement', 'zero'):
            counts = Counter()
            cheap = optimize_linked(plan, 1, strategy=strategy, work=counts)
            self.assertEqual(counts['cost'], 11)
            self.assertEqual(len(cheap), 3)
            fewer = optimize_linked(plan, 1, extra=8, strategy=strategy)
            self.assertEqual(len(fewer), 1)
            self.assertIsNone(linked_difference(plan, cheap))
            self.assertIsNone(linked_difference(plan, fewer))

    def test_zero(self):
        self.assertEqual(optimize_linked([(None, '', '')]), ())
        self.assertEqual(optimize_linked([('a',), ('b',)]), ((('a', 'b'),),))

    def test_pair_failure_still_solved(self):
        p = [(0, 'a', ''), (1, 'b', ''), (0, 'a', '')]
        q = optimize_linked(p, 4)
        self.assertIsNone(linked_difference(p, q))
        self.assertEqual(len(q), 3)

    def test_dependent(self):
        p = [(0, 'a', ''), (1, 'b', ''), (0, '', 'a')]
        self.assertIsNone(linked_difference(p, optimize_linked(p)))

    def test_limits(self):
        for limit in ('max_states', 'max_rows', 'max_tokens', 'max_cells'):
            with self.assertRaises(OverflowError):
                optimize_linked([(0, 'ab', 'c')], **{limit: 1})
        with self.assertRaises(ValueError):
            optimize_linked([('a',)], token_cost=lambda x: 0)
