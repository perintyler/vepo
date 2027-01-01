from fractions import Fraction
from itertools import product
import unittest

from information import optimize


class InformationTests(unittest.TestCase):
    def test_selector(self):
        states = list(product(range(2), repeat=3))
        menu = {"selector": [2*s + m for s, m, t in states]}
        for j in (0, 1):
            menu[str(j)] = [(t ^ m) if j == s else 0 for s, m, t in states]

        def plan(k, r):
            return optimize([1]*8, menu, budget=k, waves=r, target=[t for s, m, t in states])

        self.assertEqual(plan(1, 1).batch, ())
        self.assertEqual(plan(2, 1).information_bits, 0.5)
        root = plan(2, 2)
        self.assertEqual(root.batch, ("selector",))
        self.assertEqual(root.residual, 1)
        self.assertEqual(root.information_bits, 1)
        self.assertEqual(root.expected_jobs, 2)
        for i, (s, m, t) in enumerate(states):
            step = root.follow([2*s+m])
            self.assertEqual(step.batch, (str(s),))
            self.assertEqual(step.follow([t ^ m]).states, (i,))

    def test_cost_tie(self):
        plan = optimize([6, 1, 1], {"a": [0, 1, 0], "b": [1, 0, 0]},
                        budget=2, waves=2)
        self.assertEqual(plan.batch, ("b",))
        self.assertEqual(plan.expected_jobs, Fraction(5, 4))
        self.assertEqual(plan.follow([1]).batch, ())
        self.assertEqual(plan.follow([0]).batch, ("a",))

    def test_scale(self):
        menu = {"q": [1, 2, 1]}
        x = optimize([1, 2, 1], menu, budget=1, waves=1)
        y = optimize([1024, 2048, 1024], menu, budget=5, waves=5)
        self.assertEqual(y.residual, x.residual**1024)
        self.assertEqual(y.information_bits, 1)
        self.assertEqual(optimize([1, 2, 1], menu, budget=1, waves=0).information_bits, 0)

    def test_invalid(self):
        for w, jobs in [([], {}), ([0], {}), ([4097], {}), ([1], {"a": []}),
                        ([1], {"": [1]}), ([1], {"a": [True]}),
                        ([1], {str(i): [0] for i in range(25)})]:
            with self.assertRaises(ValueError):
                optimize(w, jobs, budget=2, waves=1)
        root = optimize([1, 1], {"q": [1, 2]}, budget=1, waves=1)
        for replies in ([], [0], [True], [1, 2]):
            with self.assertRaises(ValueError):
                root.follow(replies)
        with self.assertRaises(ValueError):
            root.follow([1]).follow([])
