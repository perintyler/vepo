"""Check the law index against complete physical and selector truth tables."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from law_index import LawIndex
from law_projection import complete
from repair_rules import labels, valid


class LawTests(unittest.TestCase):
    def enumerate_menu(self, menu):
        values = set()
        for i in range(menu.count):
            row = menu.select(i)
            self.assertEqual(menu.rank(row), i)
            values.add(row)
        self.assertEqual(len(values), menu.count)
        return values

    def test_nonmaximal(self):
        index = LawIndex({1}, [], [(1,)], {0: (1,)})
        self.assertEqual(index.count, 2)
        self.assertEqual(index.lift(set(), {1: False}), {1: True})

    def test_dropped(self):
        index = LawIndex({1, 2}, [(2,)], [(-1,)], {0: (1,), 1: (2,)})
        self.assertEqual(index.cuts, {frozenset([0])})
        self.assertIsNone(complete(index.projection.full, {0}))
        with self.assertRaises(ValueError):
            index.rank(set())
        with self.assertRaises(ValueError):
            index.rank({False})
        with self.assertRaises(ValueError):
            index.select(-1)

    def test_irreducible(self):
        index = LawIndex({1, 2}, [], [(-1,), (-1, 2), (-1, -2)], {0: (1,)})
        self.assertEqual(index.count, 5)
        self.assertEqual(index.optimum([1]*3).count, 1)
        self.assertEqual(index.optimum([0]*3).count, 5)
        self.assertEqual(index.optimum([-1]*3).cost, -3)

    def test_free(self):
        index = LawIndex(set(range(1, 101)), [], [(i,) for i in range(1, 101)], {})
        self.assertEqual(index.count, 2**100)
        self.assertEqual(index.rank(index.select(2**99)), 2**99)
        best = index.optimum([-3, 1]+[0]*98)
        self.assertEqual((best.count, best.cost), (2**98, -3))
        self.assertEqual(best.select(0), {0})
        with self.assertRaises(ValueError):
            best.rank({1})

    def test_component_cap(self):
        index = {i: (i, TRUE) for i in range(1, 19)}
        with self.assertRaises(OverflowError):
            LawIndex(set(index), [], [(-i,) for i in index],
                     {0: tuple(index)})

    def test_exhaustive(self):
        rng = Random(663)
        variables = set(range(1, 6))
        states = [dict(enumerate(row, 1)) for row in product([False, True], repeat=5)]

        def draw():
            return tuple(i*rng.choice([-1, 1]) for i in rng.sample(sorted(variables), 2))

        checked = 0
        for _ in range(160):
            obs = {i: draw() for i in range(5)}
            base = {draw() for _ in range(2)}
            extra = {draw() for _ in range(4)} - base

            def maxima(rows):
                sets = [labels(x, obs) for x in states if valid(x, rows)]
                return {frozenset(s) for s in sets if not any(s < t for t in sets)}

            full = maxima(base | extra)
            if not full:
                continue
            index = LawIndex(variables, base, extra, obs)
            accepted = set()
            for row in product([False, True], repeat=len(extra)):
                take = frozenset(j for j, enabled in enumerate(row) if enabled)
                rules = base | {index.options[i] for i in take}
                if maxima(rules) == full:
                    accepted.add(take)
                    x = next(x for x in states if valid(x, rules))
                    y = index.lift(take, x)
                    self.assertTrue(valid(y, base | extra) and labels(x, obs) <= labels(y, obs))
                checked += 1
            self.assertEqual(accepted, self.enumerate_menu(index))
            costs = [rng.randint(-2, 2) for _ in extra]
            scores = {s: sum(costs[i] for i in s) for s in accepted}
            opt = index.optimum(costs)
            self.assertEqual(opt.cost, min(scores.values()))
            self.assertEqual(self.enumerate_menu(opt), {s for s in scores if scores[s] == opt.cost})
        self.assertGreater(checked, 2000)


if __name__ == "__main__":
    unittest.main()
