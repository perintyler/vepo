"""Exhaustive proposal checks, rejection behavior and certificate validation."""

from itertools import accumulate, permutations
from operator import or_
from random import Random
import unittest
from unittest.mock import Mock

from migration_order import Budget, Scheduler
from order_space import OrderSpace, Side
from products import bits


class OrderTests(unittest.TestCase):
    def test_exhaustive(self):
        rng = Random(12901)
        tested = 0
        for n in range(8):
            paths = list(range(n))
            for _ in range(12):
                a = [rng.randrange(1 << n) for _ in range(6)]
                b = [(m & -m) | rng.randrange(1 << n) if m else 0 for m in a]
                s = Scheduler(paths, a, b, Budget())
                plan = s.solve()
                if plan["lower"] != plan["upper"]:
                    continue
                good = {order for order in permutations(bits(s.universe))
                        if all(s.cost(x) <= plan["upper"] for x in accumulate(order, or_))}
                for t in (0, 3, 17):
                    space = OrderSpace(paths, a, b, plan, t)
                    rows = {tuple(space.decode(i)) for i in range(space.size)}
                    self.assertEqual(len(rows), space.size)
                    self.assertEqual(good, {row for row in rows if space.accept(row)})
                tested += 1
        self.assertEqual(tested, 50)

    def test_ties_and_reversal(self):
        a, b = [1, 1], [3, 1]
        paths = ["x", "y"]
        s = Scheduler(paths, a, b, Budget())
        self.assertEqual([s.cost(x) for x in (0, 1, 3)], [0, 1, 0])
        side = Side(s, 0, 3, True, 2)
        self.assertEqual(side.count(3), 1)
        self.assertEqual(side.decode(3, 0), [1, 2])
        space = OrderSpace(paths, a, b, s.solve(), 0)
        self.assertTrue(space.accept([2, 1]))
        self.assertFalse(space.accept([1, 2]))

    def test_retries(self):
        paths = ["x", "y"]
        # Zero lower bound with no core, so the relaxation keeps both orders.
        p = dict(core=0, lower=0, upper=0, order=["y", "x"], pairs={}, misses=[0, 0, 0])
        space = OrderSpace(paths, [1], [3], p, 0)
        self.assertEqual(space.size, 2)
        with self.assertRaises(IndexError):
            space.decode(-1)
        with self.assertRaises(IndexError):
            space.decode(space.size)
        rng = Mock()
        rng.randrange.side_effect = [1, 1, 0]
        with self.assertRaises(OverflowError):
            space.sample(rng, trials=1)
        self.assertEqual(space.sample(rng), (0, ["y", "x"], 2))
        with self.assertRaises(ValueError):
            OrderSpace(paths, [1], [3], dict(p, order=paths))

    def test_open_interval(self):
        paths = list("abcd")
        rows = [3, 6, 12]
        plan = Scheduler(paths, rows, rows, Budget()).solve()
        with self.assertRaises(ValueError):
            OrderSpace(paths, rows, rows, plan)

    def test_many_free_digits(self):
        paths = list(range(100))
        p = dict(core=1, lower=0, upper=0, order=paths, pairs={}, misses=[0]*101)
        space = OrderSpace(paths, [], [], p)
        from math import factorial
        self.assertEqual(space.size, factorial(100))
        for rank in (0, 1, space.size//2, space.size-1):
            self.assertEqual(set(space.decode(rank)), set(bits((1 << 100)-1)))
