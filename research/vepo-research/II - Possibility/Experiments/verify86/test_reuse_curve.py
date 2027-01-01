"""Small exhaustive controls for certificates used by reuse_curve."""

from collections import Counter
from itertools import product, combinations
import unittest

from products import bits
from reuse_curve import challenge, lift, size, worst
from trace_model import classes, compile_rows, graph, profiles, propagate


class TestTrace(unittest.TestCase):
    def test_variable_cycle_and_absence(self):
        files = {"a": [0, 1], "b": [0, 1]}
        # x calls y only when present. y unconditionally calls x.
        ids, rows = compile_rows(files, [
            (("a", 0), {}),
            (("a", 1), {0: (b"x", b"X", {b"y", b"unknown"})}),
            (("b", 0), {0: (b"y", b"Y", {b"x"})}),
            (("b", 1), {0: (b"y", b"Y", {b"x"}), 1: (b"y", b"Y", {b"x"})}),
        ])
        x, y = ids[b"x"], ids[b"y"]
        self.assertEqual(graph(rows, False), {x: 0, y: x})
        self.assertEqual(graph(rows, True), {x: y, y: x})
        lo, hi = profiles(files, rows, Counter())
        self.assertEqual((size(lo[x]), size(hi[x])), (2, 4))
        self.assertEqual(lo[y], hi[y])
        self.assertEqual(size(lo[y]), 4)
        for i, expected in enumerate([1, 2]):
            a, b = profiles(files, rows, Counter(), ("a", i))
            self.assertEqual(size(a[x]), expected)
            self.assertEqual(a[x], b[x])

    def test_inconsistent_edges(self):
        with self.assertRaises(AssertionError):
            compile_rows({"p": [0, 1]}, [
                (("p", 0), {0: (b"x", b"X", set())}),
                (("p", 1), {0: (b"x", b"X", {b"x"})}),
            ])

    def test_all_three_vertex_graphs(self):
        for edges in product(range(8), repeat=3):
            g = dict(zip([1, 2, 4], edges))
            for seed in range(8):
                out = propagate(g, seed, Counter())
                for n in g:
                    seen = {n}
                    for _ in range(2):
                        seen |= {v for u in seen for v in bits(g[u])}
                    self.assertEqual(out[n], sum(seen) & seed)

    def test_lift_enumeration(self):
        parts = sorted({classes(row) for row in product(range(3), repeat=3)})
        products = list(product(parts, repeat=2))
        for primary, target in product(products, repeat=2):
            plan = lift(primary, [target], Counter())
            if plan is None:
                continue
            answers = set()
            for row in product(*(range(len(c)) for c in primary)):
                chosen = []
                for i, block in enumerate(row):
                    donors, mask = plan.get(i, ([], 0))
                    digit = 0
                    for j in donors:
                        digit = digit * len(primary[j]) + row[j]
                    b = primary[i][block]
                    options = list(bits((b & mask) or b))
                    chosen.append(options[digit % len(options)])
                answers.add(tuple(next(s for s in col if s & x)
                                  for col, x in zip(target, chosen)))
            self.assertEqual(len(answers), size(target))
        self.assertIsNone(lift(((3,), (3,)), [((1, 2), (1, 2))], Counter()))
        self.assertIsNone(lift(((3,),), [((1, 2),)], Counter()))

    def test_joint_challenge_boundary(self):
        self.assertTrue(challenge([], 7, 0, Counter()))
        self.assertFalse(challenge([], 8, 0, Counter()))

    def test_unary(self):
        clauses = [((1, 6), 2), ((3, 4), 1)]
        self.assertEqual([min(worst(clauses, 7, sum(pool))
                              for pool in combinations(bits(7), n))
                          for n in [1, 2, 3]], [2, 0, 0])
