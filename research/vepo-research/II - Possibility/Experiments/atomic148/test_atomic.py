"""Tiny legal-order oracles and rejection tests for atomic file batches."""

from collections import Counter
from itertools import permutations
from random import Random
import unittest
from unittest.mock import patch

from atomic_groups import Groups
from atomic_moves import insertion
from atomic_orders import replay, schedule
from atomic_total import certify, through
from order_blocks import Work
from products import bits


def values(order, a, b):
    mask = 0
    out = [0]
    for i in order:
        mask |= 1 << i
        out.append(sum(bool(mask & x and y & ~mask) for x, y in zip(a, b)))
    return out


def compare():
    rng = Random(14801)
    counts = Counter()
    for n in range(2, 8):
        for _ in range(12):
            clauses = [(-i, j) for i in range(1, n+1) for j in range(1, n+1)
                       if i != j and rng.random() < 0.13]
            groups = Groups(list(range(n)), clauses)
            old = [rng.randrange(1, 1 << n) for _ in range(6)]
            new = [(m & -m) | rng.randrange(1 << n) for m in old]
            a, b, up, down = groups.lift(old, new)
            optimum = None
            for order in permutations(groups.ids):
                counts["orders"] += 1
                order = list(order)
                legal = groups.repair(order)
                actual = values(legal, a, b)
                lifted = values(order, up, down)
                assert all(x <= y for x, y in zip(actual, lifted, strict=True))
                if order == legal:
                    assert lifted == actual
                    key = max(actual), sum(actual)
                    optimum = key if optimum is None else min(optimum, key)
            result = schedule(groups, a, b, up, down)
            if result["status"] == "certified":
                with patch("order_total.discover", side_effect=AssertionError):
                    checked = replay(groups, up, down, result)
                assert (checked["peak"], checked["total"]) == optimum
                counts[result["method"]] += 1
                plan = result["plan"]
            else:
                counts["open"] += 1
                assert result["lower"] <= optimum[0] <= result["upper"]
                plan = result["incumbent"]
            groups.realize(groups.repair(plan["order"]), old, new, plan["misses"])
    return counts


class AtomicTests(unittest.TestCase):
    def test_permutations(self):
        counts = compare()
        self.assertGreater(counts["core"]+counts["pivot"]+counts["activation"], 30)

    def test_moved_declaration(self):
        before = {"a": b"fn f() {}\n", "b": b"f();\n"}
        after = {"c": b"fn f() {}\n", "b": b"f();\n"}
        self.assertEqual(Groups.compile(before, after).units, [3])
        after["b"] += b"// still here\n"
        groups = Groups.compile(before, after)
        self.assertEqual(groups.units, [2, 5])
        self.assertTrue(any(len(c) == 3 for c in groups.clauses))
        with self.assertRaises(ValueError):
            Groups(list("abc"), [(-1, 2, 3)])

    def test_swap_across_incomparable(self):
        groups = Groups(list("abc"), [(-1, 3)])
        self.assertEqual(groups.repair([0, 1, 2]), [2, 1, 0])
        a, b, up, down = groups.lift([4], [4])
        self.assertEqual(values([0, 1, 2], up, down), [0, 1, 1, 0])
        self.assertEqual(values([2, 1, 0], a, b), [0, 0, 0, 0])
        with self.assertRaises(ValueError):
            groups.realize([0, 1, 2], a, b, [0, 0, 0, 0])

    def test_conditional_activations(self):
        for terms in ([(1, 1)], [(3, 7), (5, 5)], [(12, 7), (3, 5)], [(3, 4), (7, 5)]):
            best = {}
            for perm in permutations(bits(15)):
                path = [0]
                for b in perm:
                    path.append(path[-1] | b)
                cost = sum(v for m, v in terms for x in path if x & m)
                for x in path:
                    best[x] = min(best.get(x, cost), cost)
            for mask, cost in best.items():
                self.assertEqual(through(terms, 15, mask), cost)
        self.assertEqual(through([(1, 1)], 15, 7), 2)

    def test_replay(self):
        groups = Groups(list("abc"), [])
        a = [3]*3+[6]
        order, costs = insertion(groups, a, a, Work())
        plan = dict(order=order, misses=costs, upper=max(costs), lower=0, core=0, pairs={})
        result = certify(groups, a, a, plan)
        self.assertTrue(result)
        self.assertTrue(replay(groups, a, a, result)["verified"])
        with self.assertRaises(ValueError):
            replay(groups, a, a, dict(result, total=-1))
        with self.assertRaises(ValueError):
            replay(groups, a, a, dict(result, blocks=None))
        with self.assertRaises(ValueError):
            replay(groups, a, a, dict(result, blocks=result["blocks"]+[[]]))

    def test_empty(self):
        groups = Groups([], [])
        result = schedule(groups, [], [], [], [])
        self.assertEqual(result["total"], 0)
        self.assertTrue(replay(groups, [], [], result)["verified"])
