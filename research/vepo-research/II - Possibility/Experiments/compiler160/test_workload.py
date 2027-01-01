"""Exhaustive workload comparisons and corrupted proof checks."""

from copy import deepcopy
from fractions import Fraction
from itertools import permutations, product
from random import Random
import unittest
from unittest.mock import patch

from atomic_groups import Groups
from order_blocks import Work
from workload_geometry import below_edge, minimum_menu, robust
from workload_orders import select, solve


def directed(n, weights):
    arcs = list(permutations(range(n), 2))
    return [([1 << i for (i, j), w in zip(arcs, row, strict=True) for _ in range(w)],
             [(1 << i) | (1 << j) for (i, j), w in zip(arcs, row, strict=True)
              for _ in range(w)]) for row in weights]


def raw(groups, inputs, order):
    mask = 0
    vectors = [(0, 0, 0)]
    for i in order:
        mask |= groups.units[i]
        vectors.append(tuple(sum(bool(x & mask and y & ~mask) for x, y in zip(a, b))
                             for a, b in inputs))
    return vectors


class WorkloadTests(unittest.TestCase):
    def test_exhaustive(self):
        rng = Random(16001)
        for n in range(2, 6):
            for _ in range(4):
                groups = Groups(list(range(n)), [(-1, 2)] if rng.randrange(2) else [])
                inputs = directed(n, [[rng.randrange(4) for _ in range(n*(n-1))]
                                      for _ in range(3)])
                plan, _ = solve(groups, inputs)
                orders = [raw(groups, inputs, q) for q in permutations(groups.ids)
                          if groups.repair(q) == list(q)]
                for p in product(range(3), repeat=3):
                    if not sum(p):
                        continue
                    value = min(max(sum(x*w for x, w in zip(v, p)) for v in row)
                                for row in orders)
                    answer = select(plan, p)
                    self.assertEqual(Fraction(*answer["peak"]), Fraction(value, sum(p)))

    def test_robust_before_menu(self):
        labels = [((0, 4, 4),), ((4, 0, 0),), ((3, 3, 3),)]
        self.assertEqual(minimum_menu(labels, Work()), [0, 1])
        self.assertEqual(robust(labels, Work())[:2], (2, [3, 1]))

    def test_interior(self):
        a = [5, 5, 10, 5, 1, 6]
        b = [5, 5, 6, 5, 1, 10]
        groups = Groups(list("abc"), [])
        inputs = directed(3, [a, b, a])
        plan, _ = solve(groups, inputs)
        self.assertEqual(select(plan, [1, 0, 0])["peak"], [10, 1])
        self.assertEqual(select(plan, [0, 1, 0])["peak"], [10, 1])
        self.assertEqual(select(plan, [1, 1, 0])["peak"], [9, 1])
        self.assertEqual(plan["regret"], [1, 1])
        self.assertEqual(len(plan["menu"]), 2)
        self.assertEqual(solve(groups, inputs, plan)[0], plan)
        for key, failure in [("regret", [1, 2]), ("menu", []), ("worst", [0]*3),
                             ("paths", plan["paths"][:-1]), ("robust", False)]:
            with self.assertRaises(ValueError):
                solve(groups, inputs, dict(plan, **{key: failure}))
        for key in ("order", "peaks"):
            bad = deepcopy(plan)
            bad["paths"][0][key].clear()
            with self.assertRaises(ValueError):
                solve(groups, inputs, bad)
        for p in [[0]*3, [-1, 1, 2], [True, 2, 3]]:
            with self.assertRaises(ValueError):
                select(plan, p)

    def test_crossing(self):
        groups = Groups(list(range(21)), [])
        inputs = [([1, 2], [3, 3]), ([1, 2, 2], [3]*3), ([1, 1, 2], [3]*3)]
        plan, _ = solve(groups, inputs)
        self.assertTrue(plan["core"])
        self.assertEqual(len(plan["menu"]), 2)
        with patch("workload_paths.insertion", side_effect=AssertionError):
            self.assertEqual(solve(groups, inputs, plan)[0], plan)
            bad = deepcopy(plan)
            bad["paths"].pop()
            with self.assertRaises(ValueError):
                solve(groups, inputs, bad)

    def test_closed_intervals_and_ties(self):
        self.assertTrue(below_edge((2, 0, 2), (0, 2, 2), (1, 1, 2)))
        self.assertFalse(below_edge((2, 0, 2), (0, 2, 2), (1, 2, 2)))
        self.assertEqual(len(minimum_menu([((1, 1, 1),)]*2, Work())), 1)
        plan, _ = solve(Groups([], []), [([], [])]*3)
        self.assertEqual(select(plan, [1, 2, 3])["peak"], [0, 1])
