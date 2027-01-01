"""Check distinct nearest images, including physical aliases outside positive reach."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from nearest_budget import at_most
from nearest_index import Nearest
from nearest_reduce import Propagation
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import labels, valid
from test_source_effects import exhaustive


class NearestTest(unittest.TestCase):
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
            expected = {d for d, f in pairs if f == minimum}
            index = Nearest(*args)
            self.assertEqual((index.distance, index.count), (minimum, len(expected)))
            actual = set()
            obs = {j: q for j, (_, q, _) in enumerate(chunks)}
            for k in range(index.count):
                for prefer in (False, True):
                    d, old, new = index.select(k, Work(), prefer)
                    self.assertTrue(valid(old, base) and valid(new, final))
                    self.assertEqual(labels(old, obs), labels(model, obs))
                    self.assertEqual(labels(model, callers), labels(new, callers))
                    self.assertEqual(d, labels(old, obs) ^ labels(new, obs))
                    self.assertEqual(minimum, sum(old[i] != new[i] for i in old))
                    self.assertEqual(index.rank(d, Work()), k)
                    actual.add(d)
            self.assertEqual(actual, expected)

    def test_hidden_choice_preserves_nested_tie(self):
        chunks = [("a", (1, TRUE), 1), ("b", (1, 2), 2), ("a", (-3, -TRUE), 1)]
        model = dict.fromkeys([1, 2, 3], False)
        index = Nearest(model, set(), {(1,)}, {}, chunks)
        self.assertEqual((index.distance, index.count), (1, 2))
        for changed in [{0}, {0, 1}]:
            rank = index.rank(changed, Work())
            d, old, new = index.select(rank, Work())
            self.assertEqual(d, changed)
            self.assertEqual(old[2], 1 in changed)
            self.assertEqual(old[2], new[2])
        for bad in [{}, {1}, {0, 2}, {-1}, {3}, {True}]:
            with self.assertRaises(ValueError):
                index.rank(bad, Work())

    def test_signed_and_constant_aliases(self):
        chunks = [(0, (i, TRUE), 1) for i in [1, -1, -1, TRUE, -TRUE]]
        model = {1: False}
        index = Nearest(model, set(), {(1,)}, {}, chunks)
        self.assertEqual(index.select(0, Work())[0], {0, 1, 2})
        with self.assertRaises(ValueError):
            index.rank({0, 1}, Work())
        blocked = Nearest(model, set(), {(1,)}, {0: chunks[0][1]}, chunks)
        self.assertEqual((blocked.count, blocked.distance), (0, None))
        with self.assertRaises(ValueError):
            blocked.select(0, Work())
        empty = Nearest({}, set(), set(), {}, [])
        self.assertEqual(empty.select(0, Work()), (set(), {}, {}))

    def test_large_product(self):
        n = 70
        model = dict.fromkeys(range(1, 2*n+1), False)
        chunks = [(0, (i, TRUE), 1) for i in model]
        final = {(2*i+1, 2*i+2) for i in range(n)}
        index = Nearest(model, set(), final, {}, chunks)
        self.assertEqual((index.count, index.distance), (1 << n, n))
        for rank in [0, 33, (1 << n)-1]:
            d, old, new = index.select(rank, Work())
            self.assertEqual(len(d), n)
            self.assertEqual(index.rank(d, Work()), rank)
            self.assertEqual(old, model)
            self.assertTrue(valid(new, final))
        for bad in [True, -1, 1 << n]:
            with self.assertRaises(ValueError):
                index.select(bad, Work())

    def test_sequential_reduction(self):
        rows = [{1}, {1, 2}, {1, -2}]
        self.assertEqual(Propagation(rows, Work()).reduce(), {frozenset([1])})

    def test_thresholds(self):
        for n, cap in [(300, 0), (12, 4), (13, 8)]:
            rows = set()
            at_most(range(1, n+1), cap, n, rows, Work())
            for count in sorted({0, cap, cap+1, n}):
                pins = {frozenset([i if i <= count else -i]) for i in range(1, n+1)}
                self.assertEqual(simplify_units(rows | pins, Work()) is not None, count <= cap)
