"""Cross-check peeling, edge families and proof replay against tiny oracles."""

from collections import Counter
from copy import deepcopy
from random import Random
import unittest
from unittest.mock import patch

from migration_order import Budget, Scheduler
from order_blocks import Work
from order_edges import Edges
from order_portfolio import check, optimize, peel, pivot_proof
from products import bits
from test_cumulative import brute


def tiny():
    rng = Random(13801)
    for n in range(2, 8):
        for _ in range(18):
            a = [rng.randrange(1, 1 << n) for _ in range(7)]
            b = [(m & -m) | rng.randrange(1 << n) for m in a]
            yield list(range(n)), a, b


def compare():
    counts = Counter()
    for paths, a, b in tiny():
        out = optimize(paths, a, b)
        best = brute(paths, a, b)
        if out["status"] == "certified":
            with patch("order_total.discover", side_effect=AssertionError):
                replay = check(paths, a, b, out)
            assert best == (replay["peak"], replay["total"])
            counts[out["method"]] += 1
        else:
            assert out["lower"] <= best[0] <= out["upper"]
            counts["open"] += 1
    return counts


class PortfolioTests(unittest.TestCase):
    def test_optima(self):
        results = compare()
        self.assertEqual(sum(results.values()), 108)
        self.assertGreater(results["pivot"], 0)

    def test_all_edges(self):
        for paths, a, b in tiny():
            s = Scheduler(paths, a, b, Budget())
            u = s.universe
            expected = max((min(s.forced(c, i) for i in bits(c)), c)
                           for c in range(1, u+1))
            # The maximizer may be a different core with the same score.
            value, core = peel(s)
            self.assertEqual(value, expected[0])
            self.assertEqual(value, min(s.forced(core, i) for i in bits(core)))
            cost = list(map(s.cost, range(u+1)))
            for j in bits(u):
                e = Edges(s, j, Work())
                cuts = {x: max(cost[x], cost[x | j]) for x in range(u+1)
                        if not x & (e.null | j)}
                self.assertEqual(e.minimum(len(a)), min(cuts.values()))
                for threshold in set(cuts.values()):
                    self.assertEqual(sorted(e.solve(threshold, True)),
                                     [x for x, v in cuts.items() if v <= threshold])

    def test_zero_and_neutral(self):
        self.assertEqual(optimize([], [], [])["total"], 0)
        s = Scheduler(list("abc"), [3, 4], [3, 4], Budget())
        e = Edges(s, 1, Work())
        self.assertEqual(e.null, 4)
        self.assertEqual(pivot_proof(s, e, 1)["total"], 1)

    def test_joint_edge(self):
        pairs = [(x, y) for x in (1, 2, 3) for y in (1, 2, 3) if x & y]
        a, b = zip(*pairs)
        s = Scheduler(list("ab"), a, b, Budget())
        e = Edges(s, 1, Work())
        self.assertEqual(e.solve(2), 0)
        self.assertEqual(e.solve(3), 2)
        proof = pivot_proof(s, e, 3)
        self.assertEqual(proof["total"], 3)
        with self.assertRaises(ValueError):
            pivot_proof(s, e, 4)

    def test_corruption(self):
        paths, a, b, r = next((p, u, v, x) for p, u, v in tiny()
                              if (x := optimize(p, u, v)).get("method") == "pivot")
        self.assertTrue(r["blocks"])
        for key, value in (("pivot", 0), ("pivot", True), ("lower", -1),
                           ("upper", 100), ("order", []), ("misses", [])):
            bad = deepcopy(r)
            bad["plan"][key] = value
            with self.assertRaises(ValueError):
                check(paths, a, b, bad)
        for key, value in (("blocks", []), ("blocks", None), ("total", -1),
                           ("method", "other"), ("status", "unresolved")):
            with self.assertRaises(ValueError):
                check(paths, a, b, dict(r, **{key: value}))

    def test_incompatible_side_minimum(self):
        a = [3]+[12]*4+[5, 6, 9, 10]*2+[48, 96]*8
        s = Scheduler(list(range(7)), a, a, Budget())
        self.assertIsNone(pivot_proof(s, Edges(s, 32, Work()), 8))
        self.assertEqual(brute(s.paths, a, a), (8, 37))

    def test_wide_edge_set(self):
        masks = [1 | (1 << i) for i in range(1, 16)]
        s = Scheduler(list(range(16)), masks, masks, Budget())
        e = Edges(s, 1, Work())
        self.assertEqual(e.solve(8), 12_870)
        with self.assertRaises(OverflowError):
            e.solve(8, True)
