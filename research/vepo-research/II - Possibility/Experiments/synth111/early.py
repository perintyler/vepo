"""Exhaustive tests on tiny adaptive observers, including a switch trap."""

from collections import Counter
from random import Random
import unittest

from guarded_reach import labels
from pair_index import PairIndex
from synthesize import query, verify


def index(n, graph, masks):
    ids = {b"main" if i == 0 else str(i).encode(): i for i in range(len(graph))}
    return PairIndex(n, ids, graph, masks, Counter())


class PairTests(unittest.TestCase):
    def exhaust(self, t, graph, masks):
        entries = {t.anchor(k) for k in range(t.lower)}
        self.assertEqual(len(entries), t.lower)
        for k in range(t.lower):
            self.assertEqual(t.rank(t.anchor(k)), k)
        for x in range(1 << t.d.n):
            y, z = verify(t, graph, masks, x)
            self.assertTrue({y, z} <= entries)
            self.assertEqual(y, t.anchor(t.rank(x)))

    def test_switch(self):
        # When i=1 the secondary also asks for z, which main sees after
        # switching. Both i and j can then use the same donor.
        graph, masks = [[(3, 1)], [(3, 3)], [], []], [3, 4, 8, 16]
        t = index(5, graph, masks)
        self.assertEqual((t.plan.switch, t.plan.shared, t.plan.donor), (1, 12, 2))
        self.exhaust(t, graph, masks)
        self.assertEqual(t.plan.fill(2), 0)
        self.assertEqual(t.plan.fill(3), 12)
        self.assertEqual(query(t, 20, b"1")[0]["mask"], "0x1f")
        self.assertEqual(sum(r["roots"] for r in query(t, 20, None)), 4)
        with self.assertRaises(ValueError):
            query(t, 32, None)
        with self.assertRaises(ValueError):
            query(t, 0, b"missing")

    def test_wrong_polarity(self):
        # Now the paired requirement can be for zero. This candidate family
        # does not certify the graph.
        t = index(5, [[(3, 1)], [(3, -3)], [], []], [3, 4, 8, 16])
        self.assertIsNone(t.plan)
        with self.assertRaises(ValueError):
            t.addresses(1)

    def test_singletons(self):
        graph, masks = [[], [], [], []], [1, 2, 4, 8]
        t = index(4, graph, masks)
        self.exhaust(t, graph, masks)
        self.assertEqual(t.lower, 2)
        self.assertEqual(t.joint, 16)

    def test_empty_product(self):
        t = index(0, [[]], [0])
        self.assertEqual(t.lower, t.joint)
        self.assertEqual(t.addresses(0), (0, 0))

    def test_visibility_and_incomplete_search(self):
        t = index(2, [[], []], [1, 3])
        self.assertIsNone(t.plan)
        # This root has a path with inconsistent guards. Relaxation treats
        # both arcs as possible and can lose a donor.
        graph, masks = [[(1, 1)], [(2, -1)], []], [1, 1, 2]
        t = index(2, graph, masks)
        self.assertIsNone(t.plan)

    def test_random(self):
        rng = Random(11101)
        accepted = 0
        for n in range(2, 7):
            for _ in range(48):
                masks = [rng.randrange(1 << n) for _ in range(5)]
                graph = []
                for m in masks:
                    guards = [0] + [s * i for i in labels(m) for s in (-1, 1)]
                    graph.append([(rng.randrange(5), rng.choice(guards))
                                  for _ in range(rng.randrange(4))])
                t = index(n, graph, masks)
                if t.plan is not None:
                    self.exhaust(t, graph, masks)
                    accepted += 1
        self.assertGreater(accepted, 10)
        self.assertLess(accepted, 240)
