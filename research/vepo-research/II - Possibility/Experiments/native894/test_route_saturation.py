"""Cross-check monotone saturation and proof-order indexing against explicit states."""

from collections import Counter, defaultdict
from itertools import product
from random import Random
import unittest

from effect_spectrum import Budget
from repair_rules import labels, valid
from route_address import pins
from route_image import Image
from route_masks import Masks
from route_saturation import SaturatedRoute, Saturation, minimum_total_bound
from route_suffix import SuffixIndex, select_derivation
from spectrum_circuit import Circuit


class TestSaturation(unittest.TestCase):
    def test_weighted_context(self):
        rng = Random(885)
        bits = list(range(1, 6))
        for _ in range(50):
            cap = rng.randint(1, 3)
            weights = {i: rng.randint(1, cap) for i in bits}
            local = []
            for _ in range(5):
                a, b, c = rng.sample(bits, 3)
                local.append(({a, b} if rng.randrange(2) else {a}, {c},
                              {6} if rng.randrange(2) else set()))
            first = Image(bits, local, weights, cap, Budget())
            second = Saturation(bits, local, weights, cap, Budget())
            for mask in range(64):
                state = {i+1 for i in range(6) if mask >> i & 1}
                ok = first.match(first.layers[-1], state)
                self.assertEqual(ok, second.match(second.layers[-1], state))
                if ok:
                    cur = state - set(bits)
                    for step in second.trace(state):
                        self.assertFalse(step & cur)
                        self.assertLessEqual(sum(weights[i] for i in step), cap)
                        cur |= step
                        self.assertTrue(first.match(first.legal, cur))
                    self.assertEqual(cur, state)

    def test_skipped_moving_bit(self):
        dd = Saturation([1, 2], [], {1: 2, 2: 1}, 2, Budget())
        self.assertEqual(dd.layers[-1], 1)
        self.assertEqual(dd.trace({1, 2}), [{1}, {2}])

    def test_detour(self):
        start = {1: False, 2: False, 3: False}
        end = {1: True, 2: True, 3: False}
        hard = {(-1, 2, 3), (1, -2)}
        work = Budget()
        peak = minimum_total_bound(start, end, hard, 1, work)
        self.assertEqual(peak, 2)
        route = SaturatedRoute(start, end, hard, peak, work)
        self.assertEqual(route.expand(end, work), ([[1, 2]], 1))
        cur = start.copy()
        for i in (3, 1, 2, 3):
            cur[i] = not cur[i]
            self.assertTrue(valid(cur, hard))
        self.assertEqual(cur, end)

    def test_duplicate_reductions_and_guard(self):
        variables = set(range(1, 5))
        circuit = Circuit(Budget())
        edge = Masks(circuit, variables, Counter()).solve(
            variables, {(-4, 1, 2), (-3, 1, 2), (1, 2)})
        self.assertEqual(circuit.finish(edge), {0: 12})
        variables = set(range(1, 10))
        with self.assertRaisesRegex(OverflowError, "mask arity"):
            Masks(Circuit(Budget()), variables, Counter()).solve(
                variables, {tuple(sorted(variables))})

    def test_all_addresses(self):
        rng = Random(892)
        keys = range(1, 7)
        start = dict.fromkeys(keys, False)
        checked = 0

        def term(n):
            return tuple(rng.choice([-1, 1])*rng.choice(keys) for _ in range(n))

        for _ in range(180):
            end = {i: rng.choice([True, True, False]) for i in keys}
            rows = {q for q in (term(3) for _ in range(13))
                    if valid(start, [q]) and valid(end, [q])}
            rows.update(pins(start) & pins(end))
            chunks = [(0, term(2), 1) for _ in range(rng.randrange(10))]
            obs = {j: q for j, (_, q, _) in enumerate(chunks)}
            total = sum(end.values())
            low = rng.randrange(total+1)
            high = rng.randrange(low, total+1)
            try:
                index = SuffixIndex(start, end, rows, chunks, low, high, {})
            except OverflowError as exc:
                self.assertIn(str(exc), ["hidden cycle", "hidden width", "weighted hidden class"])
                continue
            oracle = defaultdict(set)
            for vals in product([False, True], repeat=6):
                y = dict(zip(keys, vals))
                if valid(y, rows):
                    oracle[frozenset(labels(y, obs))].add(sum(vals))
            todo = {q for q, degrees in oracle.items() if any(low <= d <= high for d in degrees)}
            self.assertEqual(index.n, len(todo))
            for rank in range(index.n):
                out, back = {}, {}
                q = frozenset(index.walk(rank, out))
                todo.remove(q)
                self.assertEqual((min(oracle[q]), max(oracle[q])), (out["lo"], out["hi"]))
                index.walk(None, back, q)
                self.assertEqual(back["rank"], rank)
                checked += 1
            self.assertFalse(todo)
        self.assertEqual(checked, 235)

    def test_constant_projection(self):
        start, end = {1: False}, {1: True}
        out = {}
        mid = select_derivation(start, end, set(), [], 0, 1, None, out)
        self.assertEqual(mid, start)
        self.assertEqual(out["volume"], 1)
        self.assertEqual((out["lo"], out["hi"]), (0, 1))
        with self.assertRaises(ValueError):
            select_derivation(start, end, set(), [], 0, 1, 1, {})


if __name__ == "__main__":
    unittest.main()
