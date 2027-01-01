"""Exhaustive physical comparisons for all minimum-distance ranks."""

from collections import Counter
from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from effect_spectrum import EffectSpectrum
from order_blocks import Work
from repair_rules import valid
from test_source_effects import exhaustive


class SpectrumTest(unittest.TestCase):
    def check_grid(self, args, grid, delay=2):
        # exhaustive minimizes over old aliases for each physical new assignment.
        # Distinct new assignments can still give the same visible edit.
        fees = {}
        for changes, d in exhaustive(args, grid):
            fees[changes] = min(d, fees.get(changes, d))
        truth = set(fees.items())
        index = EffectSpectrum(*args, delay=delay)
        self.assertEqual(index.counts, Counter(d for _, d in truth))
        recovered = set()
        work = Work()
        for d, count in index.counts.items():
            for r in range(count):
                changes = index.select(d, r, work)
                self.assertEqual(index.address(changes, work), (d, r))
                recovered.add((changes, d))
        self.assertEqual(recovered, truth)
        return index

    def test_alias_and_exact_flags(self):
        # The old third bit can already satisfy the new unit requirement.
        chunks = [(0, (1, TRUE), 2), (1, (2, TRUE), 3)]
        index = EffectSpectrum({1: True, 2: False, 3: False}, {(1,)}, {(1,), (3,)},
                               {0: (1, TRUE)}, chunks)
        self.assertEqual(index.counts, {0: 1, 1: 1})
        self.assertEqual(index.address([], Work()), (0, 0))
        self.assertEqual(index.select(1, 0, Work()), {1})
        for bad in [{0}, {0, 1}, {2}, {True}]:
            with self.assertRaises(ValueError):
                index.address(bad, Work())

    def test_shared_gates_and_gaps(self):
        base = {(-1, 2), (1, -2), (-3, 4), (3, -4)}
        chunks = [(0, (1,), 1), (0, (3,), 1)]
        args = dict.fromkeys(range(1, 5), False), base, base, {}, chunks
        grid = [dict(zip(args[0], row)) for row in product((False, True), repeat=4)]
        for delay in (0, 2, 8):
            index = self.check_grid(args, grid, delay)
            self.assertEqual(index.counts, {0: 1, 2: 2, 4: 1})
            for d, r in [(1, 0), (2, 2), (2, -1), (True, 0), (2, False)]:
                with self.assertRaises(ValueError):
                    index.select(d, r, Work())

    def test_degenerate(self):
        self.assertEqual(EffectSpectrum({}, set(), set(), {}, []).counts, {0: 1})
        index = EffectSpectrum({1: False}, set(), {(1,), (-1,)}, {}, [])
        self.assertFalse(index.counts)
        with self.assertRaises(ValueError):
            index.address([], Work())
        with self.assertRaises(ValueError):
            EffectSpectrum({1: False}, set(), set(), {0: (1,)}, [])

    def test_repeated_observations(self):
        chunks = [(0, (i,), 1) for i in (1, 1, -1)]
        index = EffectSpectrum({1: False}, set(), set(), {}, chunks)
        self.assertEqual(index.select(1, 0, Work()), {0, 1, 2})
        with self.assertRaises(ValueError):
            index.address({0, 2}, Work())

    def test_exhaustive(self):
        rng = Random(718)
        keys = range(1, 5)
        grid = [dict(zip(keys, row)) for row in product((False, True), repeat=4)]

        def term():
            return rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])

        for _ in range(399):
            model = rng.choice(grid)
            base = {r for r in [(term(), term()) for _ in keys] if valid(model, [r])}
            final = base | {(term(), term()) for _ in range(rng.randrange(5))}
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 4)) for _ in range(8)]
            self.check_grid((model, base, final, {0: chunks[0][1]}, chunks), grid)
        args = ({1: False}, set(), set(), {}, [(0, (1, TRUE), 1)])
        self.check_grid(args, [{1: False}, {1: True}])


if __name__ == "__main__":
    unittest.main()
