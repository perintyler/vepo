"""Exhaustive oracles for bounded routes and distinct observation ranks."""

from itertools import product
from random import Random
import unittest

from effect_spectrum import Budget
from repair_rules import labels, valid
from route_address import Prefix, interval_order, select
from route_components import Route, endpoints


def grid(keys):
    return [dict(zip(keys, v)) for v in product([False, True], repeat=len(keys))]


class TestRoute(unittest.TestCase):
    def test_reachability(self):
        rng = Random(857)
        keys = range(1, 7)
        points = grid(keys)
        start, end = points[0], points[-1]
        for _ in range(170):
            hard = set()
            for _ in range(7):
                a, b, c, d = rng.sample(list(keys), 4)
                hard.add((-a, c) + ((-b,) if rng.randrange(2) else ()) + ((d,) if rng.randrange(2) else ()))
            cap = rng.randrange(1, 5)
            w = Budget()
            states = [set(i for i in keys if x[i]) for x in points if valid(x, hard)]

            def reach(values, reverse):
                seen = []
                for mask in values:
                    if not seen or any((mask <= s if reverse else s <= mask)
                                       and len(s ^ mask) <= cap for s in seen):
                        seen.append(mask)
                return seen

            forward, reverse = reach(states, False), reach(states[::-1], True)
            if set(keys) not in forward:
                with self.assertRaisesRegex(OverflowError, "unattained"):
                    Route(start, end, hard, cap, w)
                continue
            route = Route(start, end, hard, cap, w)
            for x in points:
                mask = {i for i in keys if x[i]}
                expected = mask in forward and mask in reverse
                self.assertEqual(valid(x, route.rows), expected)
                if expected:
                    route.expand(x, w)

    def test_signed_equivalence(self):
        a = {1: False, 2: True}
        b = {1: True, 2: False}
        hard = {(-1, -2), (1, 2)}
        start, end, peak = endpoints(set(a), hard, {0: (1,)}, set(), {0}, Budget())
        self.assertEqual((start, end, peak), (a, b, 2))
        route = Route(a, b, hard, peak, Budget())
        self.assertIsNone(select(a, b, route.rows, [(0, (1,), 1)], 1, 1, None, {}))
        with self.assertRaisesRegex(OverflowError, "uniqueness"):
            endpoints(set(a), set(), {0: (1,)}, set(), {0}, Budget())

    def test_stationary(self):
        model = {1: False}
        route = Route(model, model, set(), 0, Budget())
        out = {}
        self.assertEqual(select(model, model, route.rows, [], 0, 0, None, out), model)
        self.assertEqual(out["volume"], 1)
        self.assertEqual(route.expand(model, Budget()), ([], 0))

    def test_reject_holes(self):
        with self.assertRaisesRegex(OverflowError, "weighted hidden"):
            interval_order({1: False, 2: False}, {(1, -2), (-1, 2)}, [], Budget())

    def test_rollback(self):
        a = {1: False, 2: False, 3: False}
        hard = {(-1, 2), (1, -2)}
        chunks = [(0, (1,), 1), (0, (-2,), 1), (0, (3,), 1)]
        index = Prefix(a, hard, chunks, 1, Budget())
        for j, expected in enumerate([(2, 0), (2, 2), (2, 1)]):
            result, change = index.trial(j, True)
            self.assertEqual(result, expected)
            index.undo(change)
            self.assertEqual(index.count(), (4, 2))

    def test_visible_ranks(self):
        rng = Random(863)
        keys = range(1, 5)
        points = grid(keys)
        checked = 0

        def row():
            return tuple(rng.choice((-1, 1))*rng.choice(keys) for _ in range(rng.randint(1, 3)))

        for _ in range(160):
            a = {i: rng.choice([True, False]) for i in keys}
            b = {i: not v for i, v in a.items()}
            chunks = [(0, row(), 1) for _ in range(rng.randrange(7))]
            hard = {c for c in [row() for _ in range(5)] if valid(a, [c]) and valid(b, [c])}
            obs = {j: q for j, (_, q, _) in enumerate(chunks)}
            low, high = sorted(rng.choices(range(5), k=2))

            def image(x):
                active = labels(x, obs)
                return tuple(i in active for i in obs)

            expected = {image(x) for x in points if valid(x, hard)
                        and low <= sum(x[i] != a[i] for i in keys) <= high}
            try:
                interval_order(a, hard, chunks, Budget())
            except OverflowError:
                continue
            for rank, target in enumerate(sorted(expected)):
                out = {}
                state = select(a, b, hard, chunks, low, high, rank, out)
                self.assertEqual(image(state), target)
                self.assertEqual(out["volume"], len(expected))
                checked += 1
            if not expected:
                self.assertIsNone(select(a, b, hard, chunks, low, high, None, {}))
        self.assertGreater(checked, 300)

    def test_hidden_multiplicity(self):
        a, b = dict.fromkeys(range(1, 5), False), dict.fromkeys(range(1, 5), True)
        out = {}
        select(a, b, set(), [(0, (1,), 1)], 2, 2, 0, out)
        self.assertEqual(out["volume"], 2)
        with self.assertRaisesRegex(ValueError, "rank"):
            select(a, b, set(), [(0, (1,), 1)], 2, 2, 2, {})


if __name__ == "__main__":
    unittest.main()
