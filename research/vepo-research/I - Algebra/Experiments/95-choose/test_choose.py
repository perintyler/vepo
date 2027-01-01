"""Minimum-cost distinguishing probes under decomposable constraints."""

import unittest

from choose import Choices, cheapest


class ChooseTests(unittest.TestCase):
    def test_budget(self):
        g = Choices()
        t = g.weight(range(3), 1, 1)
        p = [(i, 0, 1) for i in range(3)]
        z = cheapest(p, p, g, t, {0: 0, 1: -2, 2: -2})
        self.assertEqual(z, ((-2, {1}), (-2, {2}), (0, {0})))

    def test_orbit(self):
        g = Choices()
        t = g.weight(range(4), 0, 4)
        p = [(i, 0, 1) for i in range(4)]
        costs = dict.fromkeys(range(4), -1)
        self.assertEqual(cheapest(p, p, g, t, costs), ((-4, set(range(4))),))
        self.assertEqual(len(cheapest(p, p, g, t, costs, exact_support=False)), 5)

    def test_length_failure(self):
        g = Choices()
        t = g.weight([0, 1], 0, 2)
        z = cheapest([(0, 0, 1), (1, 1, 1)], [(1, 1, 1)], g, t, {0: 2, 1: 1})
        self.assertEqual(z, ((0, set()), (1, {1}), (2, {0})))

    def test_product(self):
        g = Choices()
        a = g.either(g.leaf([0]), g.leaf([0], [0]))
        b = g.either(g.leaf([1]), g.leaf([1], [1]))
        t = g.both(a, b)
        p = [(0, 0, 1), (1, 0, 1)]
        probes = cheapest(p, p[::-1], g, t, {0: 1, 1: 1})
        self.assertEqual(probes, ((1, {0}), (1, {1}), (2, {0, 1})))

    def test_zero(self):
        g = Choices()
        root = g.leaf([])
        self.assertEqual(cheapest([], [], g, root, {}), ())
        self.assertEqual(cheapest([(1,)], [(1,)], g, root, {}), ((0, set()),))

    def test_invalid(self):
        for same in (False, True):
            g = Choices()
            a, b = g.leaf([1]), g.leaf([0, 1])
            t = g.both(a, b) if same else g.either(a, b)
            with self.assertRaises(ValueError):
                cheapest([], [], g, t, {0: 0, 1: 0})
        g = Choices()
        t = g.leaf([1])
        with self.assertRaises(ValueError):
            cheapest([], [], g, t, {0: 0, 1: 0})
