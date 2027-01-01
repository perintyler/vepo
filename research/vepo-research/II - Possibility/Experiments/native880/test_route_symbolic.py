"""Check symbolic route proofs against explicit states and alternative schedules."""

from itertools import product
from random import Random
import unittest

from effect_spectrum import Budget
from repair_rules import labels, toggle, valid
from route_address import interval_order, pins, select
from route_branch import BranchSpectrum
from route_components import Route
from route_image import Image, SymbolicRoute
from route_packets import compact, leg


class TestSymbolicRoute(unittest.TestCase):
    def test_projection(self):
        rng = Random(877)
        keys = range(1, 6)
        grid = [dict(zip(keys, bits)) for bits in product([False, True], repeat=5)]
        checked = 0

        def row():
            return tuple(rng.choice([-1, 1])*rng.choice(keys) for _ in range(rng.randint(1, 3)))

        for _ in range(100):
            a = rng.choice(grid)
            b = {i: not v for i, v in a.items()}
            hard = {c for c in [row() for _ in range(6)] if valid(a, [c]) and valid(b, [c])}
            chunks = [(0, row(), 1) for _ in range(rng.randrange(8))]
            obs = {j: q for j, (_, q, _) in enumerate(chunks)}

            def vector(x):
                active = labels(x, obs)
                return tuple(j in active for j in obs)

            index = BranchSpectrum(a, pins(a), hard, {}, chunks)
            distances = {}
            for x in grid:
                if valid(x, hard):
                    distances.setdefault(vector(x), set()).add(sum(x[i] != a[i] for i in a))
            self.assertEqual(sum(index.counts.values()), len(distances))
            for pattern, degrees in distances.items():
                delta = labels(a, obs) ^ {j for j in obs if pattern[j]}
                d, rank = index.address(delta, Budget())
                self.assertEqual(d, min(degrees))
                self.assertEqual(index.select(d, rank, Budget()), delta)
            try:
                interval_order(a, hard, chunks, Budget())
            except OverflowError:
                continue
            expected = sorted(k for k, v in distances.items() if v & {2, 3})
            for j, pattern in enumerate(expected):
                out = {}
                x = select(a, b, hard, chunks, 2, 3, j, out, BranchSpectrum)
                self.assertEqual(vector(x), pattern)
                self.assertEqual(out["volume"], len(expected))
                checked += 1
        self.assertGreater(checked, 100)

    def test_hidden_tie(self):
        start = dict.fromkeys(range(1, 4), False)
        z = BranchSpectrum(start, pins(start), {(1, 2)}, {}, [(0, (3,), 1)])
        self.assertEqual(z.counts, {1: 1, 2: 1})

    def test_explicit_components(self):
        rng = Random(871)
        keys = range(1, 7)
        start, end = dict.fromkeys(keys, False), dict.fromkeys(keys, True)
        for _ in range(100):
            hard = set()
            for _ in range(8):
                a, b, c, d = rng.sample(list(keys), 4)
                hard.add((-a, c) + ((-b,) if rng.randrange(2) else ()) + ((d,) if rng.randrange(2) else ()))
            cap = rng.randint(2, 4)
            w = Budget()
            try:
                explicit = Route(start, end, hard, cap, w)
            except OverflowError:
                with self.assertRaises(OverflowError):
                    SymbolicRoute(start, end, hard, cap, w)
                continue
            route = SymbolicRoute(start, end, hard, cap, w)
            for bits in product([False, True], repeat=6):
                middle = dict(zip(keys, bits))
                self.assertEqual(valid(middle, explicit.rows), valid(middle, route.rows))
                if valid(middle, route.rows):
                    steps, split = route.expand(middle, w)
                    compact(route, middle, steps, split, w)

    def test_large_hub(self):
        weights = dict.fromkeys(range(1, 67), 1)
        local = []
        for i in range(3, 67):
            local.extend([({1, 2}, {i}, set()), ({i}, {1, 2}, set())])
        diagram = Image(sorted(weights), local, weights, 1, Budget())
        self.assertEqual(list(diagram.exclusions()), [])
        self.assertEqual(len(diagram.trace(set(weights))), 66)
        self.assertLess(len(diagram.nodes), 10000)

    def test_skipped_level_and_context(self):
        image = Image([1, 2, 3], [({1}, {3}, {4})], {1: 1, 2: 1, 3: 1}, 2, Budget())
        root = image.cube({0: False, 2: False, 3: True})
        after = image.up(root, 1)
        self.assertTrue(image.match(after, {1, 2, 4}))
        self.assertFalse(image.match(after, {1, 2, 3, 4}))
        self.assertFalse(image.match(after, {1, 2}))
        self.assertEqual(image.predecessor(root, {1, 2, 4}), {1})

    def test_priority(self):
        # A two-batch path exists. This off-center cut needs three.
        start, end = {1: False, 2: False, 3: False, 4: False}, dict.fromkeys(range(1, 5), True)
        route = SymbolicRoute(start, end, {(-1, 2), (1, -2)}, 2, Budget())
        middle = toggle(start, [3])
        steps, split = route.expand(middle, Budget())
        batches, j, report = compact(route, middle, steps, split, Budget())
        self.assertEqual(len(batches), 3)
        self.assertEqual(batches[:j], [[3]])
        self.assertTrue(report["attained"])

    def test_witness_can_lose(self):
        a, b = dict.fromkeys(range(1, 5), False), dict.fromkeys(range(1, 5), True)
        hard = {(-1, 2), (1, -2), (-1, 2, 3), (-4, -2, 1)}
        chosen, report = leg(a, b, hard, 2, [[3], [1, 2], [4]], Budget())
        self.assertEqual((len(chosen), report["lower"]), (3, 2))
        self.assertTrue(valid(toggle(a, [1, 2]), hard))


if __name__ == "__main__":
    unittest.main()
