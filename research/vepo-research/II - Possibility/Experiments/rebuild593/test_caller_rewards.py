"""Small exhaustive controls for both the compiler and its reward optimizer."""

from fractions import Fraction
from itertools import product
from types import SimpleNamespace
import unittest

from attached_rules import TRUE
from caller_propagation import compatible, coverage, obstructions, propagate
from caller_rewards import CutWork, Synthesis, maximize
from order_blocks import Work


def fixture():
    # Optional second caller needs reach. Reaching the first one's file
    # raises its price from one to two, making the union strictly dearer.
    engine = object.__new__(Synthesis)
    engine.domain = {0, 1}
    chunks = [("a", 0, TRUE, 1, 1, 0), ("b", 0, TRUE, 2, 1, 0)]
    engine.seed = SimpleNamespace(index=SimpleNamespace(loss=0),
                                  problem=SimpleNamespace(chunks=chunks, a=SimpleNamespace(total=1)))

    def branch(reach):
        terms = {frozenset([0]): 2 if reach else 1}
        if reach:
            terms[frozenset([1])] = 1

        def model(s):
            return sum(v for g, v in terms.items() if g & s), {1: 0 in s, 2: 1 in s}

        return SimpleNamespace(domain={0, 1} if reach else {0}, model=model,
                               require_reach=reach, terms=terms)

    engine.branches = [branch(False), branch(True)]
    return engine


class RewardsTests(unittest.TestCase):
    def test_two_branches(self):
        engine = fixture()
        costs = [0, 1, 1, 3]
        for a, b, hard in product(range(7), range(7), range(4)):
            rewards = {0: Fraction(a, 2), 1: Fraction(b, 2)}
            required = {j for j in rewards if hard >> j & 1}
            result, loss, x, actual, reach, flow = engine.optimize(rewards, required)
            oracle = min(c - sum(v for j, v in rewards.items() if i >> j & 1)
                         for i, c in enumerate(costs) if i & hard == hard)
            self.assertEqual(result, oracle)
            self.assertEqual(loss, costs[sum(1 << i for i in actual)])
            self.assertTrue(required <= actual)
            self.assertEqual(flow.subproblems, 1 if 1 in required else 2)

    def test_incidental(self):
        engine = fixture()
        # Adding a universally present third label has a zero price.
        engine.domain.add(2)
        engine.seed.problem.chunks.append(("a", 1, TRUE, TRUE, 1, 0))
        for b in engine.branches:
            b.domain.add(2)
        result, _, _, actual, _, _ = engine.optimize({}, [0])
        self.assertEqual(result, 1)
        self.assertIn(2, actual)
        self.assertEqual(engine.optimize({2: 4}, [0])[0], -3)

    def test_unsupported(self):
        for rewards, required in [({1: -1}, []), ({9: 0}, []), ({}, [3])]:
            with self.assertRaises(ValueError):
                fixture().optimize(rewards, required)

    def test_shared_charge(self):
        terms = {frozenset([1, 2]): 5}
        self.assertEqual(maximize({1, 2}, terms, {1: 3, 2: 3}, set(), 1, CutWork()),
                         (1, {1, 2}))
        self.assertEqual(maximize({1, 2}, terms, {}, {2}, 1, CutWork())[0], -5)

    def test_transform(self):
        table = [(0, 0), (4, 0), (5, 0), (6, 0)]
        self.assertEqual(coverage(table, [1, 2]), {frozenset([1]): 1, frozenset([2]): 2,
                                                   frozenset([1, 2]): 3})
        with self.assertRaises(ValueError):
            coverage([(0, 0), (1, 0), (1, 0), (3, 0)], [1, 2])

    def test_lanes(self):
        chunks = [("p", 0, TRUE, 1), ("p", 1, TRUE, 2)]
        z = propagate(chunks, [[], [0], [1], [0, 1]], [(-1, -2, 3), (-3, -4)], Work())
        self.assertEqual(z[3], 8)
        self.assertEqual(z[-4], 8)
        with self.assertRaises(ValueError):
            propagate(chunks, [[0, 1]], [(-1, -2)], Work())

    def test_obstructions(self):
        # A trigger forces the local block into the satisfying choice.
        rows = [(1, 2)]
        args = (rows, {1: False, 2: True}, {1: 0}, [[set(), {1}]], {2: 1})
        self.assertFalse(obstructions(*args, [[0, 1]], 1, Work()))
        bad = obstructions(*args, [[1, 1]], 1, Work())
        self.assertEqual(compatible([7], bad), set())
        with self.assertRaises(ValueError):
            compatible([7, 8], [(1, 2)])


if __name__ == "__main__":
    unittest.main()
