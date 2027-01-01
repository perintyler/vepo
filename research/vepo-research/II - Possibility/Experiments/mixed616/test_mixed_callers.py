"""Exact controls for mixed requirements, costs, and residual product search."""

from fractions import Fraction
from itertools import product
from random import Random
from types import SimpleNamespace
import unittest

from attached_rules import TRUE
from mixed_callers import choose
from order_blocks import Work
from price_pruning import simplify_prices
from residual_search import Infeasible, search
from weighted_buckets import Diagram, IMPOSSIBLE, ZERO, optimize, shift


class MixedTests(unittest.TestCase):
    def test_multiset_and_offsets(self):
        work = Work()
        d = Diagram(1, work)
        yes = d.make(1, ZERO, (1, 1))
        no = d.make(1, (1, 1), ZERO)
        self.assertEqual(search(d.nodes, [yes, yes, no], [1], 1, work), (2, {1: True}))
        self.assertEqual(d.combine(yes, no, True), (1, 1))
        self.assertEqual(d.combine(shift(no, 4), yes, True), shift(no, 4))
        self.assertEqual(d.combine(shift(yes, -7), no), (1, -6))
        self.assertEqual(d.combine(IMPOSSIBLE, yes), IMPOSSIBLE)
        self.assertEqual(d.combine(IMPOSSIBLE, yes, True), yes)

    def test_archive_after_compaction(self):
        d = Diagram(3, Work())
        d.make(3, ZERO, (1, 4))
        last = d.make(3, ZERO, (1, -2))
        root = d.make(1, IMPOSSIBLE, last)
        archive = {1: root}
        buckets = {3: [last]}
        d.compact(buckets, archive)
        self.assertEqual(len(d.nodes), 4)
        self.assertEqual(buckets[3][0], d.make(3, ZERO, (1, -2)))
        model = {3: False}
        d.recover([1, 2, 3], 3, archive, model)
        self.assertTrue(model[1])
        self.assertEqual(set(model), {1, 2, 3})

    def test_implied_clauses(self):
        # Given x == y, clauses x and y would each imply the other.
        rows = [(-1, 2), (-2, 1), (1,), (2,)]
        hard, _ = simplify_prices(rows, [(1, 2)], Work())
        self.assertTrue(any(len(c) == 1 for c in hard))
        with self.assertRaises(Infeasible):
            optimize({1, 2}, rows + [(-1,)], [], [], Work())
        with self.assertRaises(Infeasible):
            optimize(set(), [()], [], [], Work())
        self.assertEqual(optimize(set(), [], [(TRUE, TRUE)], [-3], Work()), (-3, {}))

    def test_exact_presence(self):
        # Label 0 occurs only if both bits hold. Label 1 needs the second bit alone.
        chunks = [("p", 0, 1, 2, 3, 1), ("q", 0, TRUE, 2, 2, 2)]
        problem = SimpleNamespace(chunks=chunks, a=SimpleNamespace(total=3, source={1, 2},
                                                                   gates={}))
        inventory = SimpleNamespace(older={0}, newer={1}, problem=problem, clauses=[])
        value, raw, _, actual = choose(inventory, {0: Fraction(-1, 2), 1: Fraction(5, 3)},
                                       forbidden={0})
        self.assertEqual((value, raw, actual), (0, 5, {1}))
        with self.assertRaises(Infeasible):
            choose(inventory, {}, {0}, {1})
        with self.assertRaises(ValueError):
            choose(inventory, {2: 2})
        with self.assertRaises(ValueError):
            choose(inventory, {1: 0.5})

    def test_small_signed_theories(self):
        rng = Random(616)
        variables = list(range(1, 8))
        for _ in range(150):
            def row():
                return tuple(i*rng.choice([-1, 1])
                             for i in rng.sample(variables, rng.randint(1, 4)))

            clauses = [row() for _ in range(10)]
            literals = variables + [-i for i in variables] + [TRUE, -TRUE]
            pairs = [(rng.choice(literals), rng.choice(literals)) for _ in range(12)]
            weights = [rng.randint(-8, 8) for _ in pairs]
            reduced, terms = simplify_prices(clauses, pairs, Work())
            values = []
            for bits in product([False, True], repeat=len(variables)):
                x = dict(enumerate(bits, 1))
                x[TRUE] = True

                def sign(t):
                    return x[abs(t)] == (t > 0)

                def feasible(rows):
                    return all(any(sign(t) for t in c) for c in rows)

                self.assertEqual(feasible(clauses), feasible(reduced))
                if feasible(clauses):
                    before = [all(sign(t) for t in c) for c in pairs]
                    self.assertEqual(before, [all(sign(t) for t in c) for c in terms])
                    values.append(sum(w for w, b in zip(weights, before, strict=True) if b))
            if not values:
                with self.assertRaises(Infeasible):
                    optimize(variables, clauses, pairs, weights, Work())
            else:
                score, x = optimize(variables, clauses, pairs, weights, Work())
                self.assertEqual(score, max(values))
                self.assertEqual(set(x), set(variables))


if __name__ == "__main__":
    unittest.main()
