"""Exhaustive and adversarial controls for the all-caller selector."""

from random import Random
import unittest

from attached_rules import TRUE
from caller_diagrams import certify, complete, facts
from caller_propagation import PAY
from conditional_prices import minimize, validate
from guarded_reach import Diagram
from order_blocks import Work


def evaluate(dag, roots, mask):
    values = [False, True]
    for i, lo, hi in dag.nodes[2:]:
        values.append(values[hi if mask >> (i-1) & 1 else lo])
    return {j for j, u in roots.items() if values[u]}


class AllCallerTests(unittest.TestCase):
    def test_conditional_prepaid(self):
        dag = Diagram(1)
        guards = {(0,): dag.literal(1), (0, 1): 1, (0, 2): 1}
        paid = minimize(dag, guards, {}, [5, 2, 2], Work())
        self.assertEqual(evaluate(dag, paid, 0), {1, 2})
        self.assertEqual(evaluate(dag, paid, 1), {0})

    def test_inconsistent_demands(self):
        with self.assertRaises(ValueError):
            facts([], [(1, TRUE), (-1, TRUE)], Work())

    def test_split_and_invalid_substitution(self):
        clauses = [(s, t, -j) for s, j in [(1627, 1), (-1627, 2)] for t in [4, -4]]
        prefs = [[(1,)], [(2,)], [(3,)]]
        work = Work()
        validate([], [0, 1], {1, 2, 3, 4, 1627}, clauses, prefs, work)
        self.assertEqual(work["splits"], 1)
        for row in [[1, 2], [-1], [0, 0], [9], []]:
            with self.assertRaises(ValueError):
                validate([], row, {1, 2, 3, 4, 1627}, clauses, prefs, work)

    def test_joint_only(self):
        clauses = [(-1, -2, 3)]
        demands = [(1, TRUE), (2, TRUE)]
        prefs = [[(-3,)]]
        rows = clauses + [(-3, PAY)]
        work = Work()
        dag, proofs = facts(rows, demands, work)
        forced = {0: proofs[PAY]}
        x = complete(dag, proofs, forced, 1, rows, {1: False, 2: False, 3: False}, work)
        certify(dag, x, forced, clauses, demands, prefs, forced, {}, work)
        self.assertEqual([evaluate(dag, x, i) for i in range(4)],
                         [set(), {1}, {2}, {1, 2, 3}])
        for bad, paid in [(x, {}), (x | {3: 0}, forced), (x | {2: 0}, forced)]:
            with self.assertRaises(ValueError):
                certify(dag, bad, paid, clauses, demands, prefs, forced, {}, work)

    def test_exhaustive(self):
        rng = Random(599)
        indices = range(6)
        sets = [{i for i in indices if s >> i & 1} for s in range(64)]
        for _ in range(60):
            dag = Diagram(4)

            def trigger():
                mask = rng.randrange(16)
                return dag.cube(mask, mask & rng.randrange(16))

            weights = [rng.randint(1, 9) for i in indices]
            guards = {tuple(sorted(rng.choice(sets[1:]))): trigger() for _ in range(12)}
            forced = {j: trigger() for j in indices}
            prices = minimize(dag, guards, forced, weights, Work())
            for mask in range(16):
                rows = evaluate(dag, guards, mask)
                paid = evaluate(dag, prices, mask)
                need = evaluate(dag, forced, mask)

                def valid(y):
                    return need <= y and all(y.intersection(row) for row in rows)

                def cost(y):
                    return sum(weights[i] for i in y)

                self.assertTrue(valid(paid))
                self.assertEqual(cost(paid), min(cost(y) for y in sets if valid(y)))


if __name__ == "__main__":
    unittest.main()
