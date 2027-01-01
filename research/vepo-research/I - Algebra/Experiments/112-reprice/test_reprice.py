"""Tests for shared order statistics over opaque tokens."""

import unittest

from choose import Choices
from reprice import compile_price, share
from surgery import Index


class SharedTests(unittest.TestCase):
    def test_chain_forces_star(self):
        def chain(order):
            edges = tuple((a, b, i) for i, (a, b) in enumerate(zip((0, *order), order)))
            return Index(len(order) + 1, tuple(order), edges, None)
        left = chain(range(1, 11))
        right = chain(range(10, 0, -1))
        result = share(left, right)
        self.assertEqual([(a, b) for a, b, *_ in result.probes],
                         [(0, i) for i in range(1, 11)])
        self.assertEqual(result.answers(lambda i, j: j not in (4, 7)), (4, 7))

    def test_simultaneous(self):
        x = Index(4, ('a',), ((0, 1, 0), (1, 2, 0), (2, 3, 0)), None)
        y = Index(4, ('b',), ((2, 0, 0), (0, 3, 0), (3, 1, 0)), None)
        result = share(x, y)
        self.assertEqual(len(result.probes), 3)
        self.assertEqual(result.answers(lambda i, j: True), (None, None))

    def test_grid(self):
        x = Index(4, (0,), ((0, 1, 0), (2, 3, 0)), None)
        y = Index(4, (1,), ((0, 2, 0), (1, 3, 0)), None)
        self.assertEqual(len(share(x, y).probes), 4)

    def test_tie_and_fallback(self):
        c = Choices()
        h = compile_price([(1,)], [('x', 1, 0)], c, c.weight(['x'], 0, 1),
                          {'x': 2}, 'x')
        ans = h.graph.answers(lambda i, j: False)
        self.assertEqual(h.lookup(ans, -1), (-1, {'x'}))
        self.assertEqual(h.lookup(ans, 0), (0, set()))
        self.assertEqual(h.lookup(h.graph.answers(lambda i, j: True), 1), (1, {'x'}))

    def test_all_alias(self):
        c = Choices()
        h = compile_price([(1,)], [('x', 1, 1)], c, c.weight(['x'], 0, 1),
                          {'x': 0}, 'x', storage=iter((0, 0, 0)))
        self.assertIsNone(h.lookup(h.graph.answers(self.fail), 2))
