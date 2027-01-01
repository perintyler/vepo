"""Small exact oracles and counterexamples for inverse Pareto certificates."""

from itertools import product
import unittest

from attached_rules import TRUE
from order_blocks import Work
from policy_cube import VisibleCube
from policy_proof import Policy, agreement, frontier, prove_exclusions
from repair_rules import labels, toggle, valid


class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.x = {1: False, 2: False, 3: True}
        self.F = {(1, 2)}
        self.K = [("left", (1,), 2), ("right", (2,), 2), ("tag", (TRUE, -3), 4)]
        self.doc = dict(mandatory=[1, 2], choices=[[]], competitors=[])

    def test_inverse(self):
        policy = Policy(self.x, [], self.F, {}, self.K, self.doc)
        self.assertEqual(len(policy.answers), 2)
        for bits in product([False, True], repeat=3):
            y = dict(zip(self.x, bits))
            actual = frontier(y, self.F, {}, self.K, Work())
            self.assertEqual(policy.matches(y), set(actual) == set(policy.answers))
        self.assertFalse(policy.matches({1: False, 2: False}))
        self.assertFalse(policy.matches(dict.fromkeys(self.x, 0)))

    def test_visible(self):
        policy = Policy(self.x, [], self.F, {}, self.K, self.doc)
        cube = VisibleCube(policy, self.K)
        self.assertEqual(cube.size, 2)
        for rank, j in product(range(2), range(2)):
            y = toggle(cube.select(rank), cube.masks[j])
            self.assertEqual(cube.inverse(labels(y, cube.observations)), (rank, j))
        for rank in [-1, 2, True]:
            with self.assertRaises(ValueError):
                cube.select(rank)
        with self.assertRaises(ValueError):
            cube.inverse({0, 1})

    def test_missing_evidence(self):
        # Missing variable drops a row. Adding a gratuitous pin leaves a
        # region with no certified competing repair.
        for ids in ([1], [1, 2, 3]):
            with self.assertRaises(ValueError):
                Policy(self.x, [], self.F, {}, self.K, dict(self.doc, mandatory=ids))

    def test_false_competitor(self):
        for mask in [frozenset(), frozenset({1}), frozenset({1, 3})]:
            with self.assertRaises(ValueError):
                prove_exclusions({(-1,), (-2,)}, [(3,)], {(3,): mask}, {(1,)}, {}, self.K,
                                 [((1, 2, 1), frozenset({1}))], Work())

    def test_tied_competitor(self):
        prove_exclusions({(-1,), (-2,)}, [(3,)], {(3,): frozenset({2})}, self.F, {}, self.K,
                         [((1, 2, 1), frozenset({1}))], Work())

    def test_matching(self):
        clauses = agreement(self.x, {1}, [{2}, {3}], Work())
        for bits in product([False, True], repeat=3):
            y = dict(zip(self.x, bits))
            self.assertEqual(valid(y, clauses), not y[1] and (not y[2] or y[3]))
        with self.assertRaises(OverflowError):
            agreement(dict.fromkeys(range(1, 16), True), set(), [set(range(1, 16))], Work())
