"""Exhaustive physical pair oracles for projected ties, priorities and witness recovery."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from effect_compile import EffectFamily
from effect_diagram import EffectDiagram
from effect_locks import LockIndex
from effect_prices import EffectPrices, witness
from order_blocks import Work
from repair_rules import labels, valid
from source_effects import protections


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
                cost, old, new = family.recover(d, Work())
                obs = {j: q for j, (_, q, _) in enumerate(chunks)}
                self.assertTrue(valid(old, base) and valid(new, final))
                self.assertEqual(labels(model, callers), labels(new, callers))
                self.assertEqual(labels(old, obs), labels(model, obs))
                self.assertEqual(labels(old, obs) ^ labels(new, obs), d)
                self.assertEqual((cost, sum(old[i] != new[i] for i in old)), (f, f))
            locks = LockIndex(family)
            blocks = set()
            success = 0
            for mask in range(1 << len(chunks)):
                locked = frozenset(i for i in range(len(chunks)) if mask >> i & 1)
                conflict = locks.explain(locked)
                if any(not locked & d for d, f in pairs):
                    self.assertIsNone(conflict)
                    success += 1
                else:
                    if not any(b <= locked for b in blocks):
                        blocks.add(locked)
                    self.assertIn(frozenset(conflict), blocks)
                    self.assertTrue(set(conflict) <= locked)
                    self.assertEqual(len(conflict), min(len(b) for b in blocks if b <= locked))
            self.assertEqual(success, locks.feasible_count() << (len(chunks)-len(locks.variables)))
            z, root = locks.minimal()
            self.assertEqual(blocks, {z.select(root, k)[0] for k in range(z.sizes[root[0]])})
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
            self.assertEqual(family.recover(prices.select(c, k), Work())[0], n)
        locks = LockIndex(family)
        self.assertEqual(locks.histogram()[0], {2: n})
        self.assertEqual(locks.feasible_count(), 3**n)

    def test_protected_prepaid(self):
        chunks = [(p, (i, TRUE), 1) for i, p in enumerate("AAB", 1)]
        x = dict.fromkeys(range(1, 4), False)
        locked = protections(chunks, [0, 0], ["A"])
        self.assertEqual(locked, {0, 1})
        for extra in [set(), {(-3,)}]:
            family = EffectFamily(x, set(), {(2, 3)} | extra, {}, chunks)
            for paid in [set(), {"A"}]:
                prices = EffectPrices(family, chunks, prepaid=paid, protected=locked)
                if extra:
                    self.assertFalse(prices.counts)
                    self.assertEqual(LockIndex(family).explain(locked), [1])
                else:
                    self.assertEqual(prices.counts, {(1, 1, 1): 1})
                    self.assertEqual(prices.select((1, 1, 1), 0), {2})
        for bad in [-1, 3, True]:
            self.assertIsNone(protections(chunks, [bad], []))
            with self.assertRaises(ValueError):
                EffectPrices(family, chunks, protected=[bad])
            with self.assertRaises(ValueError):
                family.recover({bad}, Work())
        self.assertIsNone(protections(chunks, [], ["absent"]))

    def test_shortest_and_empty_conflict(self):
        chunks = [(0, (i, TRUE), 1) for i in range(1, 6)]
        x = dict.fromkeys(range(1, 6), False)
        family = EffectFamily(x, set(), {(1, 2, 3), (4, 5)}, {}, chunks)
        self.assertEqual(LockIndex(family).explain(range(5)), [3, 4])
        self.assertEqual(LockIndex(family).explain(range(4)), [0, 1, 2])
        with self.assertRaises(ValueError):
            family.recover({0}, Work())
        family = EffectFamily(x, set(), {(1,), (-1,)}, {}, chunks)
        self.assertEqual(LockIndex(family).explain([]), [])

    def test_guards(self):
        dd = EffectDiagram()
        a = dd.singleton([0], 1)
        with self.assertRaises(ValueError):
            dd.product(a, a)
        dd.work["nodes"] = 40000
        with self.assertRaises(OverflowError):
            dd.singleton([1], 1)
