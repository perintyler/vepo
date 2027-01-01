"""Independent bounds, adverse periods and malformed receipts."""

from random import Random
from unittest import TestCase

from atomic_groups import Groups
from closure import Work as Flow
from itinerary import solve
from order_blocks import Work
from overlay_menu import Overlay
from periodic import Period, repeated
from products import bits


class PeriodTests(TestCase):
    def test_transient(self):
        g = Groups(["hub", "child"], [(-2, 1)])
        w = 10**12
        rows = [[w+1, -3*w-1], [-2*w, 3*w-2]]
        for n in (3, w//2, w-2, w-1, w, 2*w, 10**18):
            problem = Period(g, rows, w, n)
            proof = problem.propose(Flow())
            self.assertEqual(problem.verify(proof, Flow()), (max(1, w-n),)*2)

    def test_equal_middle_can_lose(self):
        g = Groups(list(range(10)), [(-i-1, (i+j) % 10 + 1)
                                     for i in range(1, 10, 2) for j in (-1, 1)])
        rows = [
            [-2, -3, 3, -3, -2, 2, 3, -3, 3, 2],
            [0, -3, 3, -3, 3, 0, 3, -3, 3, -3],
            [-2, 2, 3, -3, 3, 2, -2, -3, 3, -3],
            [3, 2, -2, -3, 3, -3, -2, 2, 3, -3],
            [3, -3, -2, 2, 3, -3, 3, 2, -2, -3],
            [3, -3, 3, 2, -2, -3, 3, -3, -2, 2],
        ]
        problem = Period(g, rows, 1, 6)
        v, upper = problem.verify(problem.propose(Flow()), Flow())
        expected, _ = solve(g, rows * 6, 1, Work())
        self.assertEqual(expected, 286)
        self.assertLess(v, expected)
        self.assertGreaterEqual(upper, expected)

    def test_both_middle_bounds(self):
        g = Groups(["x"], [])
        problem = Period(g, [[-20], [2]], 8, 4)
        receipt = dict(path=[0]*6, prices=[[0], [-8]])
        self.assertEqual(problem.verify(receipt, Flow()), (0, 1))

    def test_untrusted_path(self):
        g = Groups(["x"], [])
        problem = Period(g, [[0]], 1, 3)
        receipt = dict(path=[0, 0, 1], prices=[[], []])
        self.assertEqual(problem.verify(receipt, Flow()), (-1, 0))
        g = Groups(["a", "b"], [(-2, 1)])
        problem = Period(g, [[-7, 0], [0, 7]], 1, 5)
        r = problem.propose(Flow())
        for prices in ([[0, 2], [0, 0]], [[0], [0]], [[0, 0], [True, 0]]):
            with self.assertRaises(ValueError):
                problem.verify(dict(r, prices=prices), Flow())
        for path in ([0], [2]*6, [4]*6, [-1]*6, [0.0]*6):
            with self.assertRaises(ValueError):
                problem.verify(dict(r, path=path), Flow())

    def test_limits(self):
        g = Groups(["x"], [])
        for n in (0, 2, True, 10**18+1):
            with self.assertRaises(ValueError):
                Period(g, [[0]], 1, n)
        for rows, fee in (([], 0), ([[1.0]], 1), ([[1]]*129, 1), ([[1]], -1)):
            with self.assertRaises(ValueError):
                Period(g, rows, fee, 4)
        g = Groups(list(range(20)), [(-i, i-1) for i in range(2, 21)])
        with self.assertRaises(OverflowError):
            Period(g, [[1]*20, [-1]*20]*64, 1, 3).propose(Flow())

    def test_overlay(self):
        path = "crates/vepo-cli/src/main.rs"
        old = {path: b"fn a(){} fn main(){a()}"}
        target = {path: b"fn a(){a()} fn main(){a()}"}
        service = Overlay(old, old, target)
        n = 10**12
        result = repeated(service, [["a"], []], 10, n)
        self.assertTrue(result["exact"])
        self.assertEqual(result["cost"], n*len(target[path]))
        retry = repeated(service, [["a"], []], 10, n, result["receipt"])
        self.assertEqual(retry["cuts"], 4)
        self.assertEqual(result["cost"], retry["lower"])
        with self.assertRaises(ValueError):
            repeated(service, [["a", "a"]], 0, 6)

    def test_small(self):
        rng = Random(242)
        for _ in range(96):
            d = rng.randint(1, 5)
            g = Groups(list(range(d)), [(-j-1, i+1) for j in range(d) for i in range(j)
                                        if not rng.randrange(3)])
            rows = [[rng.randint(-7, 7) for _ in range(d)] for _ in range(rng.randint(1, 5))]
            fee = rng.randrange(6)
            n = rng.randint(3, 10)
            problem = Period(g, rows, fee, n)
            v, upper = problem.verify(problem.propose(Flow()), Flow())
            dp = {x: 0 for x in range(1 << d) if all(not g.pred[b] & ~x for b in bits(x))}
            for row in rows*n:
                dp = {x: sum(row[i] for i in g.ids if x >> i & 1)
                      + max(u - fee*(x ^ y).bit_count() for y, u in dp.items()) for x in dp}
            self.assertLessEqual(v, max(dp.values()))
            self.assertGreaterEqual(upper, max(dp.values()))
