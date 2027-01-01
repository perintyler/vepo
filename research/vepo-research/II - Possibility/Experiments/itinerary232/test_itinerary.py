"""Exact path costs, free boundaries, component separation and refusal."""

from random import Random
from unittest import TestCase

from atomic_groups import Groups
from itinerary import schedule, solve
from order_blocks import Work
from overlay_menu import Overlay
from products import bits


class ItineraryTests(TestCase):
    def test_free_prefix(self):
        groups = Groups(list("hab"), [(-2, 1), (-3, 1)])
        rows = [[-2, 0, 0], [30, 0, 0], [30, 10, 10]]
        self.assertEqual(solve(groups, rows, 1, Work()), (78, [7, 7, 7]))
        rows = [[100, 0, 0], [100, 7, 0], [100, -7, 0], [100, 0, 7]]
        self.assertEqual(solve(groups, rows, 1, Work()), (413, [7, 7, 5, 5]))

    def test_nonmaximal_cost_and_signed_leaf(self):
        groups = Groups(list("hab"), [(-2, 1), (-3, 1)])
        rows = [[90, 0, 0], [90, 8, 0], [90, -8, 0], [90, 0, 8], [-90, 0, 0]]
        work = Work()
        self.assertEqual(solve(groups, rows, 1, work), (373, [7, 7, 5, 5, 0]))
        self.assertEqual(work["suffix_components"], 1)

    def test_prerequisite_price(self):
        groups = Groups(list("hax"), [(-2, 1), (-3, 2)])
        rows = [[-10, 0, 0], [10, 0, 3], [-10, 0, 0]]
        work = Work()
        self.assertEqual(solve(groups, rows, 1, work), (8, [0, 1, 0]))
        self.assertEqual(work["cut_components"], 1)

    def test_multiple_files_and_components(self):
        groups = Groups(list("abcd"), [(-1, 2), (-2, 1), (-4, 3)])
        work = Work()
        rows = [[10, -9, 0], [-10, 0, 2]]
        value, plan = solve(groups, rows, 1, work)
        self.assertEqual(value, 8)
        self.assertEqual(plan[0], 1)
        self.assertEqual(work["cut_components"], 1)
        self.assertEqual(work["suffix_components"], 1)

    def test_limits(self):
        groups = Groups(["x"], [])
        for rows, fee in (([], 1), ([[0]]*129, 1), ([[]], 1), ([[0]], -1),
                          ([[0]], True), ([[0.0]], 0)):
            with self.assertRaises(ValueError):
                solve(groups, rows, fee, Work())
        groups = Groups(list(range(40)), [(-i, i-1) for i in range(2, 41)])
        with self.assertRaises(OverflowError):
            solve(groups, [[1]*40, [-1]*40]*64, 1, Work())

    def test_recipes(self):
        main = "crates/vepo-cli/src/main.rs"
        leaf = "crates/core/src/lib.rs"
        old = {main: b"fn main(){a();b()} fn a(){f()} fn b(){g()}",
               leaf: b"fn f(){a()} fn g(){g()}"}
        target = {main: old[main], leaf: b"fn f(){a()} fn g(){}"}
        service = Overlay(old, old, target)
        out = schedule(service, [["a"], [], ["b"]], 10)
        self.assertEqual(out["total"], len(target[leaf]))
        self.assertEqual([s["overlay"] for s in out["steps"]], [[], [], [leaf]])
        for batches in ([], [["missing"]], [["a", "a"]], ["a"]):
            with self.assertRaises(ValueError):
                schedule(service, batches, 1)

    def test_random_ideal_dp(self):
        rng = Random(232)
        for _ in range(192):
            d = rng.randint(1, 6)
            clauses = [(-i, j) for i in range(1, d+1) for j in range(1, i)
                       if not rng.randrange(4)]
            g = Groups(list(range(d)), clauses)
            legal = [x for x in range(1 << d)
                     if all(not g.pred[b] & ~x for b in bits(x))]
            rows = [[rng.choice((-21, -3, 0, 0, 3, 21)) for _ in range(d)]
                    for _ in range(rng.randint(1, 7))]
            fee = rng.randrange(4)
            dp = dict.fromkeys(legal, 0)
            for row in rows:
                dp = {x: sum(row[i] for i in g.ids if x >> i & 1)
                      + max(v - fee*(x ^ y).bit_count() for y, v in dp.items())
                      for x in legal}
            value, plan = solve(g, rows, fee, Work())
            self.assertEqual(value, max(dp.values()))
            self.assertTrue(all(x in legal for x in plan))
