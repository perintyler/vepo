"""Compare disagreement, byte optima and multiplicities to physical enumeration."""

from collections import defaultdict
from itertools import product
from random import Random
import unittest

from effect_consensus import Layer
from effect_spectrum import EffectSpectrum
from repair_rules import valid
from attached_rules import TRUE
from test_source_effects import exhaustive


class ConsensusTest(unittest.TestCase):
    def check_grid(self, args, grid):
        fees = {}
        for changes, d in exhaustive(args, grid):
            fees[changes] = min(d, fees.get(changes, d))
        by_degree = defaultdict(list)
        for changes, d in fees.items():
            by_degree[d].append(changes)
        index = EffectSpectrum(*args)
        prices = [p for _, _, p in args[-1]]
        self.assertEqual(index.counts, {d: len(xs) for d, xs in by_degree.items()})
        for d, xs in by_degree.items():
            layer = Layer(index, d, prices)
            self.assertEqual(layer.freq, tuple(sum(j in x for x in xs) for j in range(len(prices))))
            points = {x: (sum(len(x ^ y) for y in xs), sum(prices[i] for i in x)) for x in xs}
            cap = (min(b for h, b in points.values())+max(b for h, b in points.values()))//2
            h, b = min(pair for pair in points.values() if pair[1] <= cap)
            winners = {x for x, pair in points.items() if pair == (h, b)}
            tree = (0, (1, 3, 10**18), 17) if len(prices) >= 2 else 1
            for bound in {h, max(x for x, _ in points.values())}:
                result, _ = layer.search(cap, bound, tree)
                self.assertEqual(result[:3], (h, b, len(winners)))
                self.assertLessEqual(set(result.examples), winners)
            if h:
                self.assertIsNone(layer.search(cap, h-1, tree)[0])

    def test_exhaustive(self):
        rng = Random(718)
        keys = range(1, 5)
        grid = [dict(zip(keys, row)) for row in product((False, True), repeat=4)]

        def term():
            return rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])

        for _ in range(400):
            model = rng.choice(grid)
            base = {r for r in [(term(), term()) for _ in keys] if valid(model, [r])}
            final = base | {(term(), term()) for _ in range(rng.randrange(5))}
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 4)) for _ in range(8)]
            self.check_grid((model, base, final, {0: chunks[0][1]}, chunks), grid)

    def test_unit_and_fixed(self):
        self.check_grid(({}, set(), set(), {}, []), [{}])
        data = {1: False}, set(), {(1,)}, {}, [(0, (1,), 3), (1, (-1,), 2)]
        self.check_grid(data, [{1: True}, {1: False}])
        layer = Layer(EffectSpectrum(*data), 1, [3, 2])
        self.assertIsNone(layer.search(4, 9, 1)[0])
        for bad in (0, True, (0, 1, (0, 2, 3)), (2, 3, 4)):
            with self.assertRaises(ValueError):
                layer.search(5, 9, bad)

    def test_equal_loss(self):
        data = {1: False, 2: False}, set(), set(), {}, [(0, (1,), 1), (1, (2,), 2)]
        index = EffectSpectrum(*data)
        # There are two loss minimizers, only one at the cheapest bill.
        for prices, expected in [([1, 2], (2, 1, 1)), ([0, 0], (2, 0, 2))]:
            layer = Layer(index, 1, prices)
            for tree in (1, (0, 2, 3)):
                winner, _ = layer.search(2, 2, tree)
                self.assertEqual(winner[:3], expected)


if __name__ == "__main__":
    unittest.main()
