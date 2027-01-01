import unittest
from fractions import Fraction as F
from random import Random

from erasure import estimate, _step, _sample


class ErasureTests(unittest.TestCase):
    def test_empty_and_absent(self):
        for edges in ((), (0, 3), (2,)):
            out = estimate(2, edges, ((0, 2),), 0, rng=Random(1))
            self.assertEqual((out.mean, out.proposals), (0, 0))

    def test_routing(self):
        # At m=1 the edge group starts at 12 with one crossing slot.
        self.assertEqual(_step(1, 1, (2,), 0, lambda x: int(bool(x)), 12), F(-1))
        self.assertIs(type(_step(1, 1, (2,), 2, lambda x: 1, 13)), int)
        self.assertEqual(_step(1, 1, (2,), 2, lambda x: 1, 13), 0)
        self.assertEqual(_step(1, 1, (2,), 0, lambda x: 0, 13), 2)
        self.assertEqual(_step(1, 1, (2,), 0, lambda x: 0, 14), 0)
        # Zero current needs no walk, even though the endpoints differ.
        self.assertEqual(_sample(1, 1, (2,), 0, 2, lambda x: int(bool(x)), None), F(1, 2))

    def test_uniform_one_missing(self):
        rows = ((0, 2), (1, 0))*500
        a = estimate(2, (3,), rows, 0, rng=Random(322))
        self.assertEqual(a, estimate(2, (3,), rows, 0, rng=Random(322)))
        self.assertLess(abs(a.mean - 1), F(1, 5))
        self.assertGreaterEqual(a.second_moment, a.mean**2)

    def test_guards(self):
        for rows in ((), ((0, 1),), ((2, 0),), ((True, 0),), ((1, 4),)):
            with self.assertRaises(ValueError):
                estimate(2, (3,), rows, 0, rng=Random(0))
        with self.assertRaisesRegex(ValueError, "proposal limit"):
            estimate(2, (3,), ((0, 0),), 0, rng=Random(0), limit=1)
