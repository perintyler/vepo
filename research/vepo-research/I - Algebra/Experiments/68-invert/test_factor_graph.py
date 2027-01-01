"""Blind recovery of exact products, including ambiguous counts."""

import unittest
from itertools import product
from collections import Counter

from binary_normal import normalize_binary
from factor_graph import factor_binary


def tree(words):
    graph = [[]]
    final = Counter()
    for w in words:
        i = 0
        for x in w:
            j = len(graph)
            graph[i].append((x, j, 1))
            graph.append([])
            i = j
        final[i] += 1
    return graph, {0: 1}, final


class FactorTests(unittest.TestCase):
    def test_overlaps(self):
        plan = [('bab', 'a'), ('', 'ba'), ('b', 'b'), ('', 'ab'), ('', 'abab')]
        words = [''.join(p) for p in product(*plan)]
        self.assertEqual(factor_binary(*tree(words)), normalize_binary(plan))

    def test_long_run(self):
        plan = [('', 'abc')] * 5 + [('', 'abc' * 3)]
        words = [''.join(p) for p in product(*plan)]
        self.assertEqual(factor_binary(*tree(words)), normalize_binary(plan))

    def test_divergent(self):
        plan = [('x', 'xy'), ('ab',), ('abc', 'd'), ('ab', 'ca')]
        words = [''.join(p) for p in product(*plan)]
        self.assertEqual(factor_binary(*tree(words)), normalize_binary(plan))

    def test_correlated(self):
        self.assertIsNone(factor_binary(*tree(['aa', 'ab', 'ba', 'cc'])))
        self.assertIsNone(factor_binary(*tree(['', 'a', 'a', 'bb'])))
        self.assertIsNone(factor_binary(*tree(['a', 'b', 'b', 'b'])))

    def test_signed_trap(self):
        # (1 + a^3) is divisible by 1 + a over the integers.
        self.assertEqual(factor_binary(*tree(['', 'aaa'])), normalize_binary([('', 'aaa')]))
        self.assertIsNone(factor_binary(*tree(['', 'a', 'aa', 'bba'])))

    def test_constants(self):
        self.assertEqual(factor_binary([[]], {0: 2}, {0: 4}), (((), ()),) * 3)
        self.assertIsNone(factor_binary([[]], {0: 1}, {0: 3}))
        with self.assertRaises(ValueError):
            factor_binary(*tree([]))

    def test_limits(self):
        with self.assertRaises(OverflowError):
            factor_binary(*tree(['x']), max_steps=1)
