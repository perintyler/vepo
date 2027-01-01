"""Independent tiny oracles for signed resource tables and hard-cap counts."""

from itertools import product
from math import prod
from random import Random
import unittest

from attached_inverse import satisfies
from budget_frontier import join, locate
from budget_window import flexible
from order_blocks import Work
from resource_blocks import add, solve


class ResourceTests(unittest.TestCase):
    def test_signed(self):
        rng = Random(564)
        for _ in range(400):
            variables = set(range(1, rng.randrange(1, 11)+1))
            x = {j: rng.choice([False, True]) for j in variables}

            def row(width):
                size = rng.randint(1, min(len(variables), width))
                return tuple(j*rng.choice([-1, 1]) for j in rng.sample(sorted(variables), size))

            clauses = [row(4) for _ in range(rng.randrange(15))]
            terms = [(row(2), rng.choice([False, True]), rng.randint(-5, 7), rng.randint(-8, 8))
                     for _ in range(rng.randint(1, 14))]
            found = solve(variables, clauses, terms, x, Work())
            exact = {}
            for values in product([False, True], repeat=len(variables)):
                a = dict(zip(variables, values))
                if not all(satisfies(c, a) for c in clauses):
                    continue
                h = v = 0
                mask = sum(1 << j for j in variables if x[j] != a[j])
                for lits, baseline, weight, cost in terms:
                    if all(a[abs(i)] == (i > 0) for i in lits) != baseline:
                        h += weight
                        v += cost
                exact.setdefault(h, []).append((v, mask))
            self.assertEqual(found.keys(), exact.keys())
            for h, rows in exact.items():
                cost, mask = min(rows)
                self.assertEqual(found[h], (cost, sum(c == cost for c, _ in rows), mask))

    def test_conflict_filter(self):
        # Leaving the original loss unpaid requires at least one other loss.
        change = [-3, 4, 5, 1]
        self.assertEqual(flexible([[0, 1, 2]], change, 1, Work()), {0, 1, 3})
        with self.assertRaises(ValueError):
            flexible([], change, 1, Work())

    def test_margin_at_equality(self):
        rows = join([{0: (0, 1, 0), 1: (1, 1, 1)}], 1, 1, 1, Work())
        self.assertEqual(rows, [(0, 0, 1, 0, 1)])
        self.assertEqual(rows[0][-1], 1-rows[0][0])

    def test_caps(self):
        rng = Random(566)
        refusals = 0
        for _ in range(600):
            price = rng.randrange(1, 6)
            tables = []
            for j in range(rng.randint(1, 6)):
                table = {0: (0, 1, 0)}
                for k in range(rng.randrange(1, 4)):
                    add(table, rng.randrange(-6, 12), rng.randrange(0, 25), 1,
                        (k+1) << (j*2), Work())
                tables.append(table)
            choices = []
            for selected in product(*(t.items() for t in tables)):
                total = sum(h for h, _ in selected)
                loss = sum(v for _, (v, _, _) in selected)-price*total
                choices.append((total, loss, prod(n for _, (_, n, _) in selected)))
            rows = join(tables, price, 500, 20, Work())
            for limit in range(21):
                h, cost, count, _, gap = rows[locate(rows, limit)]
                low = min(v for d, v, _ in choices if d <= limit)
                ways = sum(n for d, v, n in choices if d <= limit and v == low)
                self.assertEqual(low, cost-price*h)
                if limit-h < gap:
                    self.assertEqual(ways, count)
                else:
                    refusals += 1
                    self.assertGreaterEqual(ways, count)
        self.assertGreater(refusals, 0)


if __name__ == "__main__":
    unittest.main()
