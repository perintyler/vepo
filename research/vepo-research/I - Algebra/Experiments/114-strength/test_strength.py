"""Certificates for mixed measurements."""

import unittest
from collections import Counter
from dataclasses import replace
from itertools import combinations

from strength import plan, spans


class StrengthTests(unittest.TestCase):
    def test_dense_and_sparse(self):
        graph = [*combinations(range(5), 2), (4, 5), (5, 6)]
        answer = plan(graph, 2)
        self.assertEqual(answer.cost, 10)
        self.assertEqual(len(answer.strong), 4)
        self.assertEqual(answer.weak, ((4, 5), (5, 6)))
        self.assertTrue(answer.certified())
        self.assertFalse(replace(answer, forests=()).certified())
        values = [0, 7, 7, 0, 2, 3, 3]
        self.assertEqual(answer.evaluate(lambda a, b: values[a] == values[b],
                                         lambda a, b: values[b] - values[a]),
                         {(a, b): values[a] == values[b] for a, b in graph})

    def test_prufer(self):
        graph = [*combinations(range(5), 2), *((i, 5 + 3*i + j)
                                               for i in range(3) for j in range(3))]
        answer = plan(graph, 2, balance=True)
        self.assertEqual(max(Counter(i for e in answer.strong + answer.weak for i in e).values()), 4)

    def test_sparse(self):
        star = [(0, i) for i in range(1, 100)]
        self.assertEqual(plan(star, 1).strong, ())
        self.assertEqual(plan(star, 2).cost, 99)

    def test_paths_outside_block(self):
        self.assertTrue(spans([0, 1, 0, 1], [(0, 1), (2, 3)], [(1, 3)]))
        self.assertFalse(spans([0, 1, 0, 1], [(0, 1), (2, 3)], [(1, 2)]))

    def test_validation(self):
        self.assertTrue(plan([], 1).certified())
        self.assertEqual(plan([(5, 5), (3, 5), (5, 3)], 10**30).cost, 1)
        with self.assertRaises(ValueError):
            plan([(0, 1)], 0)
