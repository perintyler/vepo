from fractions import Fraction
import unittest

from planner import plan


def initial():
    return {0: 0, 1: 0, 2: 0, 4: 0, 8: 0, 16: 0, 32: 0, 63: 1}


class PlannerTests(unittest.TestCase):
    def test_overlapping_chains(self):
        unread = [7, 15, 31, 56, 57, 59]
        self.assertEqual([plan(initial(), unread, waves=r).worst
                          for r in range(1, 4)], [6, 4, 3])
        self.assertIsNone(plan(initial(), unread[:-1], waves=6).worst)

    def test_two_triples(self):
        known = initial()
        menu = {7, 56, 3, 24}
        self.assertEqual(plan(known, menu, waves=1).worst, 4)
        self.assertIsNone(plan(known, menu, waves=2, budget=2).worst)
        first = plan(known, menu, waves=2)
        self.assertEqual(first.worst, 3)
        self.assertEqual(first.batch, (7,))
        known[7] = 1
        self.assertEqual(plan(known, menu - {7}, waves=1).batch, (3,))
        known[7] = 0
        second = plan(known, menu - {7}, waves=1, budget=2)
        self.assertEqual(second.batch, (56, 24))
        known[56] = 1
        known[24] = Fraction(2, 3)
        done = plan(known, [3], waves=0, budget=0)
        self.assertEqual(done.worst, 0)
        self.assertEqual(done.witness.effect.lo, Fraction(2, 3))

    def test_known(self):
        self.assertIsNone(plan(initial(), [], waves=4).worst)
        known = {0: 9, 1: 11, 2: 12, 3: 14}
        self.assertIsNone(plan(known, [], waves=0).worst)
        known[3] -= Fraction(1, 3)
        self.assertEqual(plan(known, [], waves=0).witness.effect.hi, Fraction(-1, 3))

    def test_invalid(self):
        for unread in ([3, 3], [1], [True], [-1], [64], list(range(9))):
            with self.assertRaises(ValueError):
                plan(initial(), unread, waves=1)
        for known in ({}, {0: 1, 3: 1}, {**initial(), 7: 1.0}):
            with self.assertRaises(ValueError):
                plan(known, [], waves=1)
        for limits in (dict(waves=True), dict(waves=-1), dict(waves=1, budget=-1)):
            with self.assertRaises(ValueError):
                plan(initial(), [], **limits)
