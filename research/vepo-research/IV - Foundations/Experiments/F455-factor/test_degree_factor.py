import unittest
from itertools import combinations, product
from random import Random

from degree_factor import _perfect, factor


def degrees(edges, n):
    row = [0] * n
    for x, y in edges:
        row[x] += 1
        row[y] += 1
    return tuple(row)


def matchable(graph, sites):
    if not sites:
        return True
    x = sites[0]
    return any(matchable(graph, [z for z in sites[1:] if z != y])
               for y in graph[x] if y in sites)


class FactorTests(unittest.TestCase):
    def check_matching(self, graph):
        mate = _perfect(graph)
        self.assertEqual(mate is not None, matchable(graph, list(range(len(graph)))))
        if mate is not None:
            for x, y in enumerate(mate):
                self.assertIn(y, graph[x])
                self.assertEqual(mate[y], x)

    def test_triangle_with_leaf(self):
        # The first augmentation takes 0-1. Growing from 2 must expose
        # the exit through 0 by reversing the odd cycle.
        graph = [[1, 2, 3], [0, 2], [0, 1], [0]]
        self.assertEqual(_perfect(graph), [3, 2, 1, 0])

    def test_every_six_vertex_graph(self):
        pairs = list(combinations(range(6), 2))
        for bits in range(1 << len(pairs)):
            graph = [[] for _ in range(6)]
            for i, (u, v) in enumerate(pairs):
                if bits & (1 << i):
                    graph[u].append(v)
                    graph[v].append(u)
            self.check_matching(graph)

    def test_larger_graphs(self):
        rng = Random(455)
        for n in (8, 10, 12):
            for _ in range(48):
                graph = [[] for _ in range(n)]
                for u, v in combinations(range(n), 2):
                    if rng.randrange(3) == 0:
                        graph[u].append(v)
                        graph[v].append(u)
                for row in graph:
                    rng.shuffle(row)
                self.check_matching(graph)

    def test_all_demands_through_four_vertices(self):
        for n in range(5):
            pairs = list(combinations(range(n), 2))
            for mask in range(1 << len(pairs)):
                edges = tuple(e for i, e in enumerate(pairs) if mask & (1 << i))
                possible = {degrees((e for i, e in enumerate(edges) if bits & (1 << i)), n)
                            for bits in range(1 << len(edges))}
                for demands in product(*(range(d + 1) for d in degrees(edges, n))):
                    selected = factor(edges, demands)
                    self.assertEqual(selected is not None, demands in possible)
                    if selected is not None:
                        self.assertEqual(tuple(sorted(set(selected))), selected)
                        self.assertEqual(degrees((edges[i] for i in selected), n), demands)

    def test_invalid_and_infeasible(self):
        self.assertIsNone(factor((), (1,)))
        self.assertIsNone(factor(((0, 1),), (0, 1)))
        for edge in ((1, 0), (0, 0), (-1, 0), (0, 2), (0, True), (1,), [0, 1]):
            with self.assertRaises(ValueError):
                factor((edge,), (0, 0))
        with self.assertRaises(ValueError):
            factor(((0, 1), (0, 1)), (1, 1))
        for invalid in ((True,), (-1,), (0.0,), []):
            with self.assertRaises(ValueError):
                factor((), invalid)
