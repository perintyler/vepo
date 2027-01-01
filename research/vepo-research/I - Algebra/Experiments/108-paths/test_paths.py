import unittest
from itertools import combinations

from paths import edge_order, vertex_paths


class PathTests(unittest.TestCase):
    def test_order(self):
        graph = list(combinations(range(4), 2))+[(7, 8), (8, 9), (7, 9)]
        order = edge_order(graph)
        self.assertEqual(sorted(order), sorted(graph))
        for v in range(4):
            hits = [i for i, e in enumerate(order) if v in e]
            self.assertTrue(any(b == a+1 for a, b in zip(hits, hits[1:])))

    def test_hard(self):
        case = vertex_paths(combinations(range(4), 2))
        self.assertEqual(case.index().edges, case.edges)
        self.assertEqual(sum(map(len, case.history().optimum())), case.baseline()+3)
        self.assertEqual(max(map(len, case.incidence())), 2)

    def test_guards(self):
        for graph in ([], [(1, 1)], [(0, 1), (1, 0)], [(0, i) for i in range(1, 5)]):
            with self.assertRaises(ValueError):
                vertex_paths(graph)
