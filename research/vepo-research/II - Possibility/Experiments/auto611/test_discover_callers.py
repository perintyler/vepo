"""Exhaustive controls for learned caller policies and their pricing primitives."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from caller_propagation import PAY
from caller_resolution import resolvent
from demand_learning import holds, synthesize
from guarded_reach import Diagram
from order_blocks import Work
from payment_search import negative, optimize


class DiscoveryTests(unittest.TestCase):
    def exhaustive(self, n, hard, demands, prefs, weights):
        work = Work()
        variables = set(range(1, n+1))
        dag, roots = synthesize(variables, hard, demands, prefs, weights, work)
        assignments = [dict(enumerate(bits, 1)) for bits in product([False, True], repeat=n)]

        def valid(x, clauses):
            return all(any(x.get(abs(t), True) == (t > 0) for t in row) for row in clauses)

        def score(x):
            return sum(w for w, group in zip(weights, prefs, strict=True) if not valid(x, group))

        for mask in range(1 << len(demands)):
            clauses = hard + [(t,) for k, row in enumerate(demands) if mask >> k & 1
                              for t in row]
            answer = {j: holds(dag, roots[j], mask) for j in variables}
            self.assertTrue(valid(answer, clauses))
            self.assertEqual(score(answer), min(score(x) for x in assignments if valid(x, clauses)))
            for i, group in enumerate(prefs):
                self.assertEqual(holds(dag, roots.get(PAY+i, 0), mask), not valid(answer, group))
        return work

    def test_small_domains(self):
        rng = Random(611)
        for _ in range(120):
            def clause():
                return tuple(j * rng.choice([-1, 1])
                             for j in rng.sample(range(1, 7), rng.randrange(1, 4)))

            # All positive bits witness joint feasibility, including signed hard clauses.
            hard = [c for c in (clause() for _ in range(10)) if max(c) > 0]
            demands = [(rng.randrange(1, 7), rng.randrange(1, 7)) for _ in range(3)]
            prefs = [[clause() for _ in range(rng.randrange(1, 3))] for _ in range(6)]
            self.exhaustive(6, hard, demands, prefs, [rng.randrange(1, 5) for _ in prefs])

    def test_resolution_and_free_bits(self):
        # No unit propagation can refute this unpaid preference.
        square = [(i, j) for i in (1, -1) for j in (2, -2)]
        work = self.exhaustive(4, [(1, -1)], [(TRUE, -3)], [square], [2])
        self.assertGreater(work["deep"], 0)
        with self.assertRaises(ValueError):
            resolvent((1,), (2,), 1)
        with self.assertRaises(ValueError):
            synthesize({1, 2}, square, [], [], [], Work())

    def test_substitution_requires_every_used_clause(self):
        # The first preference supplies both antecedents. Each other supplies only one.
        self.exhaustive(3, [(-1, -2, -3)], [(TRUE, 3)],
                        [[(1,), (2,)], [(1,)], [(2,)], [(1,), (2,)]], [3, 2, 5, 1])

    def test_invalid_domain(self):
        for row in [(1, PAY, PAY+1), (0,), (2,), (-PAY,)]:
            with self.assertRaises(ValueError):
                synthesize({1}, [row], [], [[(1,)]], [1], Work())
        with self.assertRaises(ValueError):
            synthesize({1}, [], [(1,), (-1,)], [], [], Work())
        with self.assertRaises(ValueError):
            synthesize({1}, [], [], [[(1,)]], [0], Work())

    def test_price_separator(self):
        dag = Diagram(8)
        rows = {(0, i+1): dag.literal(i % 8 + 1) for i in range(36)}
        weights = [77] + [i % 11 + 1 for i in range(36)]
        work = Work()
        result = optimize(dag, rows, {}, weights, work)
        self.assertGreater(work["pivots"], 0)
        for mask in range(256):
            paid = {i for i, u in result.items() if holds(dag, u, mask)}
            leaves = {i+1 for i in range(36) if mask >> (i % 8) & 1}
            self.assertTrue(0 in paid or leaves <= paid)
            self.assertEqual(sum(weights[i] for i in paid),
                             min(77, sum(weights[i] for i in leaves)))

    def test_signed_dependent_terms(self):
        rng = Random(612)
        for _ in range(50):
            dag = Diagram(7)
            terms = {dag.cube(k, k & rng.randrange(128)): rng.randint(-10, 10)
                     for k in rng.sample(range(128), 15)}
            terms[1] = rng.randint(-5, 5)
            result = negative(dag, terms, Work())
            for mask in range(128):
                actual = sum(v for u, v in terms.items() if holds(dag, u, mask))
                self.assertEqual(holds(dag, result, mask), actual < 0)


if __name__ == "__main__":
    unittest.main()
