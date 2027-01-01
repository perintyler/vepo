"""Small implication, visit and proof-input checks."""

from itertools import product
from random import Random
import unittest

from item_family import recover
from order_blocks import Work
from visit_proof import (companion, implications, minimum_hits, profiles,
                         reachable, visit_bounds)


class ProofTests(unittest.TestCase):
    def test_implication_orientations(self):
        rng = Random(319)
        for _ in range(60):
            ids = range(1, 6)
            clauses = []
            for _ in range(8):
                i, j, k = rng.sample(list(ids), 3)
                clauses.append(rng.choice([(-i, j), (-i, -j, k), (-i, j, k)]))
            graph = implications(ids, clauses, Work())
            for bits in product((False, True), repeat=5):
                if all(any(bits[abs(x)-1] == (x > 0) for x in row) for row in clauses):
                    self.assertTrue(all(bits[a-1] <= bits[b-1]
                                        for a in ids for b in graph[a]))

    def test_false_core_rejected(self):
        # The only path with multiple switches wraps a second path.
        labels = {1: 0, 2: 1, 3: 0}
        clauses = [(-1, 2), (-2, 3)]
        self.assertEqual(profiles(labels, clauses, [[0]], 1, 1, Work()), [{0}])
        with self.assertRaises(ValueError):
            profiles(labels, clauses, [[1]], 1, 1, Work())

    def test_strict_chain(self):
        labels = {1: 0, 2: 1, 3: 0, 4: 2, 5: 0}
        graph = {i: [i+1] if i < 5 else [] for i in labels}
        reach = reachable(graph, Work())
        order, path = visit_bounds(labels, reach, 1, Work())
        self.assertEqual((path, order[1, 3], order[3, 5]), (0, 1, 1))
        with self.assertRaises(ValueError):
            visit_bounds(labels, reach, 2, Work())

    def test_hitting_set_layer(self):
        cores = [{0, 1}, {1, 2}, {0, 2}]
        self.assertEqual(minimum_hits(cores, Work()), [{0, 1}, {0, 2}, {1, 2}])

    def test_companion_includes_interval(self):
        a, b, c, d = [(p, 0) for p in range(4)]
        graph = {a: {b}, b: {c}, c: set(), d: set()}
        costs = {a: 100, b: 40, c: 1, d: 5}
        self.assertEqual(companion(graph, costs, a, 3, 2, Work()), 105)
        with self.assertRaises(ValueError):
            companion(graph, costs, a, 3, 1, Work())

    def test_stream_and_precedence(self):
        plan = dict(batches=[[0], [0]], fragments={"0": [[-1, 2], [2, 2]]})
        streams = [[(-1, b"a\n"), (2, b"b\n")]]
        self.assertEqual(recover([0, 0], streams, [(-2, 1)], plan), {1: 0, 2: 1})
        with self.assertRaises(ValueError):
            recover([0, 0], streams, [(-1, 2)], plan)
        plan["fragments"]["0"][0][1] = 1
        with self.assertRaises(ValueError):
            recover([0, 0], streams, [], plan)
