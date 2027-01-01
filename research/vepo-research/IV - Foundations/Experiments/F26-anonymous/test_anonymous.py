from fractions import Fraction
from math import exp, log
from random import Random
import unittest

from anonymous import plan, target_loads


class AnonymousTests(unittest.TestCase):
    def test_small(self):
        self.assertEqual(plan(3, 1, 3, 1).ratio, Fraction(19, 27))
        self.assertEqual(plan(3, 3, 3, 1).ratio, Fraction(2, 9))
        self.assertEqual(plan(3, 3, 3, 2).ratio, Fraction(2, 3))
        self.assertEqual(plan(3, 3, 3, 3).ratio, 1)
        self.assertEqual(plan(3, 2, 0, 4).ratio, 0)
        self.assertEqual(plan(4, 2, 2, 10).ratio, Fraction(1, 6))

    def test_replay(self):
        p = plan(5, 3, 8, 3)
        rng = Random(26)
        for _ in range(10):
            history = p.simulate(rng)
            self.assertLessEqual(len(history), 3)
            self.assertLessEqual(sum(map(len, history)), 8)
            attempted = set()
            for wave in history:
                self.assertFalse(attempted.intersection(wave))
                attempted.update(wave)

    def test_loads(self):
        x, cost = target_loads(1000, 3, .5)
        self.assertAlmostEqual(sum(x), log(1000) - log(-log(.5)))
        self.assertAlmostEqual(exp(x[0])-1, x[1])
        self.assertAlmostEqual(cost, sum(v * exp(-sum(x[:i])) for i, v in enumerate(x)))
        for args in [(0, 1, 0, 1), (3, 4, 1, 1), (1, 1, -1, 1), (1, 1, 0, 0)]:
            with self.assertRaises(ValueError):
                plan(*args)
        with self.assertRaises(ValueError):
            target_loads(10, 2, 1)
