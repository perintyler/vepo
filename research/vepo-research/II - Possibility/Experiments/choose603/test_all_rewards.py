"""Controls for ordered scalar compilation and selection with incidental rewards."""

from fractions import Fraction
from random import Random
from types import SimpleNamespace
import unittest

from all_rewards import Optimizer
from attached_rules import TRUE
from guarded_reach import Diagram
from order_blocks import Work
from scalar_costs import Scalar


class PriceTests(unittest.TestCase):
    def test_constant_cost(self):
        s = Scalar(Diagram(3), {1: 4, 0: 9}, 2, Work())
        self.assertEqual(s.choose([1, 0, 3], 2), (2, 7))
        self.assertEqual(s.evaluate(0), 6)

    def test_skips_and_sharing(self):
        d = Diagram(5)
        a, b = d.literal(2), d.literal(4)
        either = d.apply(a, b, True)
        s = Scalar(d, {either: 5, b: 2}, 0, Work())
        self.assertEqual(s.choose([1, 1, 1, 1, 1], 0), (-3, 21))
        self.assertEqual(s.choose([1, 0, 1, 1, 1], 8), (3, 31))
        with self.assertRaises(ValueError):
            s.choose([0, -1, 0, 0, 0], 0)

    def test_exact_signed_sums(self):
        rng = Random(603)
        for _ in range(80):
            dag = Diagram(7)
            prices = {}
            for _ in range(14):
                k = rng.randrange(128)
                prices[dag.cube(k, rng.randrange(128) & k)] = rng.randrange(-9, 10)
            s = Scalar(dag, prices, 10, Work())
            costs = []
            for x in range(128):
                bits = [0, 1]
                for j, lo, hi in dag.nodes[2:]:
                    bits.append(bits[hi if x >> (j-1) & 1 else lo])
                costs.append(10 + sum(a*bits[u] for u, a in prices.items()))
                self.assertEqual(costs[-1], s.evaluate(x))
            for _ in range(12):
                r = [rng.randrange(10) for _ in range(7)]
                k = rng.randrange(128)
                expected = [3*v - sum(r[i] for i in range(7) if x >> i & 1)
                            for x, v in enumerate(costs)]
                best, chosen = s.choose(r, k, 3)
                self.assertEqual(chosen & k, k)
                self.assertEqual(best, expected[chosen])
                self.assertEqual(best, min(v for x, v in enumerate(expected) if x & k == k))

    def test_actual_set(self):
        # Both caller labels occur together, so rewarding one retains the other.
        chunks = [("p", i, TRUE, 1, 1, 0) for i in range(2)]
        p = SimpleNamespace(chunks=chunks, a=SimpleNamespace(total=2))
        seed = SimpleNamespace(index=SimpleNamespace(loss=0), problem=p)
        dag = Diagram(2)
        u = dag.apply(dag.literal(1), dag.literal(2), True)

        def model(active):
            return (4 if active else 0), {1: bool(active)}

        selector = SimpleNamespace(seed=seed, inputs=[0, 1], weights=[4], base=0,
                                   roots={10000: u}, dag=dag, model=model, mapping="tiny")
        engine = Optimizer(selector)
        objective, loss, _, actual = engine.optimize({0: Fraction(7, 3)})
        self.assertEqual((objective, loss, actual), (Fraction(-1, 3), 4, {0, 1}))
        for rewards, required in [({0: -1}, []), ({}, [2]), ({1: 1.25}, [])]:
            with self.assertRaises(ValueError):
                engine.optimize(rewards, required)
