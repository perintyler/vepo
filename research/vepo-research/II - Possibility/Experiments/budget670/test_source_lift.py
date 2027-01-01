"""Compare exact grounded repairs with physical truth tables."""

from collections import defaultdict
from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from lift_front import LiftFront, support
from order_blocks import Work
from repair_rules import holds, labels, toggle, valid
from source_lift import decode


class TestLift(unittest.TestCase):
    def test_support(self):
        p = (1, 1, 1)
        self.assertIsNotNone(support(p, [p, (2, 0, 1), (0, 2, 1)], Work()))
        q = (11, 2092, 16)
        self.assertIsNone(support(q, [q, (11, 2188, 14), (11, 1960, 17)], Work()))

    def test_rank(self):
        x = {i: False for i in range(1, 241)}
        rows = [(i, i+1) for i in range(1, 241, 2)]
        index = LiftFront(x, rows, {}, [])
        cost = (0, 0, 120)
        self.assertEqual(index.best(), cost)
        self.assertEqual(index.plans[cost].count, 2**120)
        self.assertIsNone(index.best((None, None, 119)))
        ranks = [0, 1, 2**119, 2**120-1]
        self.assertEqual(len({index.mask(cost, i) for i in ranks}), len(ranks))
        for i in ranks:
            self.assertTrue(valid(toggle(x, index.mask(cost, i)), rows))
        for k in (-1, 2**120, True):
            with self.assertRaises(ValueError):
                index.mask(cost, k)

    def test_inactive(self):
        index = LiftFront({1: False}, [(1,)], {0: (1, TRUE)}, [])
        self.assertIsNone(index.best())
        self.assertIsNone(LiftFront({}, [()], {}, []).best())
        self.assertEqual(LiftFront({}, [], {}, []).best(), (0, 0, 0))

    def test_paths(self):
        x = {1: False, 2: True}
        chunks = [("a", (1, TRUE), 7), ("a", (1, TRUE), 3), ("a", (-1, 2), 2)]
        index = LiftFront(x, [(1,), (-2,)], {}, chunks)
        self.assertEqual(index.best(), (1, 12, 2))
        self.assertIsNone(index.best((0, None, None)))
        with self.assertRaises(ValueError):
            index.best((-1, None, None))

    def test_decode(self):
        for ids in ([0], [True], [1, 1], "1"):
            self.assertIsNone(decode(dict(mapping="k", active=ids), "k", {1}))
        self.assertIsNone(decode(dict(mapping="x", active=[1]), "k", {1}))
        self.assertEqual(decode(dict(mapping="k", active=[1]), "k", {1, 2}), {1: True, 2: False})

    def test_oracle(self):
        rng = Random(670)
        variables = set(range(1, 7))
        masks = [frozenset(i for i, b in enumerate(row, 1) if b)
                 for row in product([False, True], repeat=6)]

        def term():
            return rng.choice([*range(1, 7), *range(-6, 0), TRUE, -TRUE])

        for _ in range(240):
            x = {i: bool(rng.randrange(2)) for i in variables}
            rows = [tuple(i*rng.choice([-1, 1]) for i in rng.sample(sorted(variables), 2))
                    for _ in range(5)]
            chunks = [(rng.randrange(3), (term(), term()), rng.randrange(1, 40)) for _ in range(10)]
            obs = {j: (term(), term()) for j in range(2)}
            index = LiftFront(x, rows, obs, chunks)
            feasible = defaultdict(set)
            for mask in masks:
                y = toggle(x, mask)
                if not valid(y, rows) or labels(x, obs) != labels(y, obs):
                    continue
                changed = [(p, size) for p, terms, size in chunks
                           if all(holds(x, t) for t in terms) != all(holds(y, t) for t in terms)]
                cost = (len({p for p, _ in changed}), sum(n for _, n in changed), len(mask))
                feasible[cost].add(mask)
            expected = {c for c in feasible if not any(
                c != d and all(a <= b for a, b in zip(d, c)) for d in feasible)}
            self.assertEqual(index.plans.keys(), expected)
            for c, plan in index.plans.items():
                self.assertEqual(plan.count, len(feasible[c]))
                self.assertEqual({index.mask(c, i) for i in range(plan.count)}, feasible[c])
                self.assertEqual(index.best(c), c)
            caps = (rng.randrange(4), rng.randrange(150), rng.randrange(7))
            allowed = [c for c in feasible if all(a <= b for a, b in zip(c, caps))]
            best = min(allowed, key=lambda c: (c[1], c[0], c[2]), default=None)
            self.assertEqual(index.best(caps), best)


if __name__ == "__main__":
    unittest.main()
