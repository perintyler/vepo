"""Exhaustive physical pair oracles for projected ties, priorities and witness recovery."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from effect_compile import EffectFamily
from effect_diagram import EffectDiagram
from effect_prices import EffectPrices, witness
from repair_rules import labels, valid


def exhaustive(args, grid):
    model, base, final, callers, chunks = args
    obs = {j: q for j, (_, q, _) in enumerate(chunks)}
    active = labels(model, obs)
    before = [x for x in grid if valid(x, base) and labels(x, obs) == active]
    pairs = set()
    for y in grid:
        if valid(y, final) and labels(y, callers) == labels(model, callers):
            flips = min(sum(x[i] != y[i] for i in y) for x in before)
            pairs.add((frozenset(labels(y, obs) ^ active), flips))
    return pairs


class TestEffects(unittest.TestCase):
    def test_exhaustive(self):
        rng = Random(712)
        keys = range(1, 5)
        grid = [dict(zip(keys, row)) for row in product((False, True), repeat=4)]

        def row():
            return tuple(rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE]) for _ in range(2))

        for _ in range(200):
            model = rng.choice(grid)
            base = {r for r in [row() for _ in keys] if valid(model, [r])}
            final = base | {row() for _ in range(3)}
            chunks = [(rng.randrange(3), row(), rng.randrange(1, 6)) for _ in range(8)]
            callers = {0: chunks[0][1]}
            args = model, base, final, callers, chunks
            pairs = exhaustive(args, grid)
            expected = {(d, f) for d, f in pairs if not any(
                s <= d and g <= f and (s != d or g != f) for s, g in pairs)}
            family = EffectFamily(*args)
            dd = family.diagram
            self.assertEqual(family.count, len(expected))
            for k in range(family.count):
                d, f = dd.select(family.root, k)
                self.assertIn((d, f), expected)
                self.assertEqual(dd.rank(family.root, d), (k, f))
            paths = {p for p, _, _ in chunks}
            for prepaid in [set(), paths, {min(paths)}]:
                weights = [rng.randrange(1, 4) for _ in chunks]
                prices = EffectPrices(family, chunks, weights, prepaid)
                points = {((len({chunks[i][0] for i in d}-prepaid),
                            sum(weights[i] for i in d), f), d) for d, f in pairs}
                frontier = {(c, d) for c, d in points if not any(
                    t != c and all(x <= y for x, y in zip(t, c)) for t, v in points)}
                self.assertEqual(sum(prices.counts.values()), len(frontier))
                for c, d in frontier:
                    self.assertEqual(prices.select(c, prices.rank(c, d)), d)

    def test_hidden_aliases_and_ties(self):
        x = {1: False, 2: False, 3: False}
        chunks = [(0, (i, TRUE), 1) for i in [1, 2]] + [(1, (3, -TRUE), 10)]
        args = x, set(), {(1, 2), (-1, -2)}, {}, chunks
        family = EffectFamily(*args)
        prices = EffectPrices(family, chunks)
        c = (1, 1, 1)
        self.assertEqual(prices.counts, {c: 2})
        for i in [0, 1]:
            d = prices.select(c, i)
            self.assertEqual(d, {1-i})
            actual, old, new, _ = witness(*args, d, c[2])
            self.assertEqual(actual, c)
            self.assertEqual(old[3], new[3])
        with self.assertRaises(ValueError):
            EffectPrices(family, chunks[::-1])
        for bad in [-1, 2, True]:
            with self.assertRaises(ValueError):
                prices.select(c, bad)
        with self.assertRaises(ValueError):
            prices.rank(c, {1, 2})
        for bad in [[1, 2], [1, 2, 0], [1, 2, False]]:
            with self.assertRaises(ValueError):
                EffectPrices(family, chunks, bad)
        with self.assertRaises(ValueError):
            EffectPrices(family, chunks, prepaid={2})

    def test_proper_subset_with_greater_physical_cost(self):
        x = dict.fromkeys(range(1, 5), False)
        base = {(-3, 1), (-4, 1)}
        chunks = [(0, (i, TRUE), 1) for i in (1, 2)]
        family = EffectFamily(x, base, base | {(1,), (2, 3), (2, 4)}, {}, chunks)
        self.assertEqual(EffectPrices(family, chunks).counts, {(1, 1, 3): 1, (1, 2, 2): 1})

    def test_shared_path(self):
        chunks = [(p, (i, TRUE), 1) for i, p in enumerate("pqq", 1)]
        family = EffectFamily(dict.fromkeys(range(1, 4), False), set(), {(1, 2), (3,)}, {}, chunks)
        self.assertEqual(EffectPrices(family, chunks).counts, {(1, 2, 2): 1})
        self.assertEqual(EffectPrices(family, chunks, prepaid={"p"}).counts, {(1, 2, 2): 2})

    def test_independent(self):
        n = 64
        x = dict.fromkeys(range(1, 2*n+1), False)
        chunks = [(0, (i, TRUE), 1) for i in x]
        final = {(2*i+1, 2*i+2) for i in range(n)}
        family = EffectFamily(x, set(), final, {}, chunks)
        prices = EffectPrices(family, chunks)
        c = (1, n, n)
        self.assertEqual(prices.counts, {c: 1 << n})
        for k in (0, 7, (1 << n)-1):
            self.assertEqual(prices.rank(c, prices.select(c, k)), k)

    def test_guards(self):
        dd = EffectDiagram()
        a = dd.singleton([0], 1)
        with self.assertRaises(ValueError):
            dd.product(a, a)
        dd.work["nodes"] = 40000
        with self.assertRaises(OverflowError):
            dd.singleton([1], 1)
