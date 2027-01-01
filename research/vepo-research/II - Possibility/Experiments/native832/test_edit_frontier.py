"""Tradeoffs against exhaustive visible outputs from all admissible physical pairs."""

from itertools import product
from math import comb
from random import Random
import unittest

from attached_rules import TRUE
from edit_frontier import Point, frontier, supported
from effect_spectrum import Budget
from factored_spectrum import FactoredProof
from frontier_price import maximize
from repair_rules import valid
from source_tradeoffs import choose
from test_source_effects import exhaustive


class TestFrontier(unittest.TestCase):
    def trial(self, args, grid):
        pairs = exhaustive(args, grid)
        expected = {(y, d) for y, d in pairs if not any(x == y and g < d for x, g in pairs)}
        index = FactoredProof(*args, delay=8)
        for bills in ([v for _, _, v in args[-1]], [j % 5-2 for j in range(index.size)]):
            for d in {0, 1} | {g for _, g in expected}:
                costs = {y: (len(y), sum(bills[j] for j in y)) for y, g in expected if g == d}
                values = list(costs.values())
                efficient = sorted({(k, b) for k, b in values if not any(
                    i <= k and j <= b and (i, j) != (k, b) for i, j in values)})
                rows = frontier(index, d, bills, Budget())
                self.assertEqual([r[:2] for r in rows], efficient)
                for r in rows:
                    self.assertEqual(costs[r.changes], r[:2])
                    self.assertEqual(values.count(r[:2]), r.count)

    def test_exhaustive(self):
        rng = Random(718)
        keys = range(1, 5)
        grid = [dict(zip(keys, s)) for s in product((False, True), repeat=4)]

        def term():
            return rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])

        for _ in range(399):
            model = rng.choice(grid)
            base = {r for r in [(term(), term()) for i in keys] if valid(model, [r])}
            final = base | {(term(), term()) for i in range(rng.randrange(5))}
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 4)) for j in range(8)]
            self.trial((model, base, final, {0: chunks[0][1]}, chunks), grid)
        for chunks in ([], [(0, (1, TRUE), 1)]):
            self.trial(({1: False}, set(), set(), {}, chunks), [{1: False}, {1: True}])
        base = {(-1, 2), (1, -2), (-3, 4), (3, -4)}
        chunks = [(0, (i,), 1) for i in (1, 1, -1, 3, -3)]
        self.trial((dict.fromkeys(keys, False), base, base, {}, chunks), grid)

    def test_caps(self):
        rows = [Point(k, b, 1, frozenset(range(k))) for k, b in [(1, 8), (2, 6), (3, 3)]]
        self.assertEqual(supported(rows), {0, 2})
        self.assertEqual(choose(rows, None), rows[0])
        self.assertIsNone(choose(rows, 0))
        for limit in (1, 2, 3, 4):
            self.assertEqual(choose(rows, limit), rows[min(limit, 3)-1])
        self.assertIsNone(choose([], None))
        with self.assertRaises(ValueError):
            choose(rows, -1)

    def test_aliases(self):
        # The hidden switch supplies two shortest physical pairs per visible edit.
        model = {1: False, 2: False, 3: False}
        chunks = [(0, (1,), 4), (0, (2,), 4)]
        index = FactoredProof(model, set(), set(), {}, chunks)
        rows = frontier(index, 1, [4, 4], Budget())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][:3], (1, 4, 2))
        self.assertIn(rows[0].changes, [{0}, {1}])
        self.assertEqual(frontier(index, 3, [4, 4], Budget()), [])
        self.assertEqual(choose(frontier(index, 0, [4, 4], Budget()), 0).edits, 0)

    def test_large_tie(self):
        model = dict.fromkeys(range(1, 81), False)
        chunks = [(0, (i,), 1) for i in model]
        index = FactoredProof(model, set(), set(), {}, chunks)
        row, = frontier(index, 40, [1]*80, Budget())
        self.assertEqual(row[:3], (40, 40, comb(80, 40)))

    def test_above_chord(self):
        for m in (2, 5, 11):
            model = dict.fromkeys(range(1, m+2), False)
            total = m*m+m+1
            tags = [(0, (i+1,), total-i*i-i) for i in range(m+1)]
            shared = [(1, tuple(-i for i in range(j+1, m+2)), 1) for j in range(1, m+1)]
            index = FactoredProof(model, set(), set(), {}, tags+shared)
            bills = [v for _, _, v in tags+shared]
            rows = frontier(index, 1, bills, Budget())
            self.assertEqual([r[:3] for r in rows], [(i+1, total-i*i, 1) for i in range(m+1)])
            self.assertEqual(supported(rows), {0, m})
            flat = frontier(index, 1, [m+1-2*i for i in range(m+1)]+[1]*m, Budget())
            self.assertEqual(len(flat), m+1)
            self.assertEqual(supported(flat), set(range(m+1)))

    def test_price(self):
        n = 40
        lines = [(n, -1)]+[(n-3**(n-i)*(i+1), 3**(n-i)-1) for i in range(n)]

        def evaluate(x):
            v, slope = min((a+b*x, b) for a, b in lines)
            return v, slope, None

        work = Budget()
        self.assertEqual(maximize(n, evaluate, work)[:2], (0, n))
        self.assertGreater(work["bisect"], 0)

    def test_invalid(self):
        index = FactoredProof({1: True}, set(), set(), {}, [(0, (1,), 1)])
        for bad in ([], [False], [1.5]):
            with self.assertRaises(ValueError):
                frontier(index, 0, bad, Budget())
        with self.assertRaises(OverflowError):
            frontier(index, 0, [1 << 8192], Budget())
        with self.assertRaises(ValueError):
            frontier(index, -1, [1], Budget())
        with self.assertRaises(OverflowError):
            frontier(index, 1, [1], Budget(search=5000))


if __name__ == "__main__":
    unittest.main()
