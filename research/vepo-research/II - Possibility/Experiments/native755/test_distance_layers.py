"""Differential checks for minimum physical distance and exactly one more."""

from itertools import combinations, product
from random import Random
import unittest

from attached_rules import TRUE
from distance_layers import DistanceLayers
from layer_diagram import low_mass
from order_blocks import Work
from repair_rules import labels, valid
from test_source_effects import exhaustive


class LayersTest(unittest.TestCase):
    def test_invisible_payment_does_not_create_another_output(self):
        visible = range(1, 5)
        model = dict.fromkeys(range(1, 6), False)
        final = {tuple(visible)} | {(-a, -b) for a, b in combinations(visible, 2)}
        chunks = [(0, (i, TRUE), 1) for i in visible]
        index = DistanceLayers(model, set(), final, {}, chunks)
        self.assertEqual((index.minimum, index.counts), (1, (4, 0)))
        with self.assertRaises(ValueError):
            index.select(1, 0, Work())
        with self.assertRaises(ValueError):
            index.rank(1, {0}, Work())

    def test_singular_and_regular_mass(self):
        self.assertEqual(low_mass((0, 21), (0, 2), (0, 5), Work()), (0, 6))
        self.assertEqual(low_mass((12, 23), (1, 2), (2, 3), Work()), (4, 9))
        self.assertEqual(low_mass((0, 12), (1, 2), (2, 3), Work()), (0, 4))
        with self.assertRaises(ValueError):
            low_mass((0, 13), (0, 2), (0, 5), Work())

    def test_product(self):
        n = 70
        model = dict.fromkeys(range(1, 2*n+1), False)
        chunks = [(0, (i, TRUE), 1) for i in model]
        final = {(2*i+1, 2*i+2) for i in range(n)}
        index = DistanceLayers(model, set(), final, {}, chunks)
        self.assertEqual(index.counts, (1 << n, n*(1 << (n-1))))
        for grade, count in enumerate(index.counts):
            for rank in [0, count//2, count-1]:
                delta, _, _ = index.select(grade, rank, Work())
                self.assertEqual(len(delta), n+grade)
                self.assertEqual(index.rank(grade, delta, Work()), rank)
                with self.assertRaises(ValueError):
                    index.rank(1-grade, delta, Work())
        for inputs in [(2, 0), (False, 0), (0, True), (1, -1), (1, index.counts[1])]:
            with self.assertRaises(ValueError):
                index.select(*inputs, Work())

    def test_empty_and_infeasible(self):
        index = DistanceLayers({}, set(), set(), {}, [])
        self.assertEqual(index.counts, (1, 0))
        self.assertEqual(index.select(0, 0, Work()), (set(), {}, {}))
        blocked = DistanceLayers({1: False}, set(), {(1,)}, {0: (1, TRUE)},
                                 [(0, (1, TRUE), 1)])
        self.assertEqual((blocked.minimum, blocked.counts), (None, (0, 0)))
        with self.assertRaises(ValueError):
            blocked.rank(0, (), Work())

    def test_exhaustive(self):
        rng = Random(718)
        keys = range(1, 5)
        grid = [dict(zip(keys, s)) for s in product([False, True], repeat=4)]

        def term():
            return rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])

        for _ in range(400):
            model = rng.choice(grid)
            base = {r for r in [(term(), term()) for _ in keys] if valid(model, [r])}
            final = base | {(term(), term()) for _ in range(rng.randrange(5))}
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 4)) for _ in range(8)]
            callers = {0: chunks[0][1]}
            args = model, base, final, callers, chunks
            pairs = exhaustive(args, grid)
            minimum = min((f for d, f in pairs), default=None)
            index = DistanceLayers(*args)
            self.assertEqual(index.minimum, minimum)
            seen = set()
            for grade in (0, 1):
                expected = {d for d, f in pairs if f == minimum+grade} - seen
                self.assertEqual(index.counts[grade], len(expected))
                actual = set()
                for k in range(index.counts[grade]):
                    delta, old, new = index.select(grade, k, Work(), True)
                    self.assertTrue(valid(old, base) and valid(new, final))
                    self.assertEqual(labels(model, callers), labels(new, callers))
                    self.assertEqual(minimum+grade, sum(old[i] != new[i] for i in keys))
                    self.assertEqual(index.rank(grade, delta, Work()), k)
                    actual.add(delta)
                self.assertEqual(actual, expected)
                seen.update(actual)


if __name__ == "__main__":
    unittest.main()
