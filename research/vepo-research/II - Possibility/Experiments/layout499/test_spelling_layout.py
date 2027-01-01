from collections import Counter
from random import Random
import unittest

from spelling_cost import Work, subsets
from spelling_cover import minimum_entries
from spelling_files import assemble, contributions, expanded, family, providers
from spelling_layout import Fees, eliminate, optimize, sizes, width_floors


class FileLayoutTest(unittest.TestCase):
    def test_move_and_absence(self):
        paths, pairs, stable = contributions([
            ({"a": "old", "s": "same"}, {"a": {b"ax"}, "s": {b"b"}}),
            ({"c": "new", "s": "same"}, {"c": {b"ax"}, "s": {b"b"}})])
        self.assertEqual(paths, ["a", "c"])
        self.assertEqual(providers(pairs, stable), ({b"b"}, {b"ax": (1, 2)}))
        self.assertEqual([b"ax" in assemble(pairs, stable, x) for x in range(4)],
                         [True, False, True, True])

    def test_correlated_scores_and_empty(self):
        pairs = [({b"ax", b"by"}, {b"az", b"bz"}), ({b"xyz"}, set()),
                 (set(), {b"xyz"}), ({b"az"}, set())]
        profile = {2: Counter({b"ax": 5, b"az": 3, b"xy": 1}),
                   3: Counter({b"xyy": 6, b"xyz": 9})}
        work = Work()
        tables, models, menus = family(pairs, set(), profile, work)
        self.assertFalse(any(len(w) == 3 for w in assemble(pairs, set(), 2)))
        for n, model in models.items():
            with self.assertRaises(ValueError):
                minimum_entries(model, work, prices=[0] * n)
            feasible = set(range(1, 1 << n))
            for x in range(16):
                d = tables[n].encode(w for w in assemble(pairs, set(), x) if len(w) == n)
                costs = tables[n].direct(d)
                self.assertEqual(costs, [sum(r[x & m] for m, r in row) for row in model.roots])
                winners = sum(1 << j for j, v in enumerate(costs) if v == min(costs))
                feasible = {m for m in feasible if m & winners}
                self.assertEqual(min(costs[j] for j in menus[n]), min(costs))
            self.assertEqual(sum(model.prices[j] for j in menus[n]),
                             min(sum(v for j, v in enumerate(model.prices) if mask >> j & 1)
                                 for mask in feasible))
        costs = [sizes(list(expanded(models, menus, a, work)))[0] for a in range(16)]
        for a in range(16):
            result = optimize(models, menus, work, a)
            self.assertEqual(result["minimum"], min(costs))
            self.assertEqual(costs[result["origin"]], min(costs))

    def test_signed_orientation_fees(self):
        rng = Random(499)
        for _ in range(100):
            scope = rng.randint(1, 31)
            scores = [{m: rng.choice([-3, -1, 1, 3])
                       for m in subsets(scope) if rng.random() < 0.5} for _ in range(4)]
            diagram = Fees(Work())
            fees = diagram.charges(scores)
            values = {}
            for origin in subsets(scope):
                rows = []
                for polynomial in scores:
                    row = Counter()
                    for t, v in polynomial.items():
                        for m in subsets(t):
                            if (t ^ m) & ~origin == 0:
                                row[m] += v * (-1) ** (origin & m).bit_count()
                    rows.append(row)
                values[origin] = sizes(rows)[0]
                self.assertEqual(diagram.value(fees, origin), values[origin])
            opt, layout = diagram.minimum(fees)
            self.assertEqual(opt, min(values.values()))
            self.assertEqual(opt, values[layout])

    def test_scope_elimination(self):
        rng = Random(496)
        for _ in range(40):
            terms = {m: rng.randint(-9, 9) for m in range(64) if rng.randrange(3)}
            values = [sum(v for m, v in terms.items() if x & m == m) for x in range(64)]
            cost, x = eliminate(terms, Work())
            self.assertEqual(cost, min(values))
            self.assertEqual(cost, values[x])
        self.assertEqual(eliminate({1: 1, 3: -2}, Work()), (-1, 3))
        with self.assertRaises(OverflowError):
            eliminate({(1 << 22) - 1: 1}, Work())

    def test_width_threshold(self):
        floors = width_floors([{1: 127, 3: 1}, {3: -128}], Work())
        self.assertEqual(floors, dict(product=0, fan=2, owner=1, change=256, updates=2))
