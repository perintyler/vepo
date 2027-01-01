"""Exhaustive checks of the uncertainty certificate on small edit systems."""

from fractions import Fraction
from random import Random
from unittest import TestCase

from atomic_groups import Groups
from bulk_bounds import gain
from order_blocks import Work
from prepare_base import Preparation
from test_routes import bfs


class TestPreparation(TestCase):
    def test_extreme_projections(self):
        for n, edges, r, ties in (
            (0, [], 0, 1),
            (1, [], 1, 2),
            (3, [(-2, 1), (-3, 2)], 1, 4),
            (4, [], 2, 6),
        ):
            g = Groups(list(range(n)), edges)
            z = Preparation(g).certificate()
            self.assertEqual(z["regret"], [str(r)]*2)
            self.assertEqual(z["optimal_count"], ties)

    def test_fair_signs(self):
        # Two independent sign pairs give a gain of one if either is all positive.
        self.assertEqual(gain([(3, 0), (3, 1)], {}, Work()), (7, 4))
        # An overwritten script is charged only once for the shared action.
        rows = [(3, 1), (7, 0), (12, 1)]
        total, width = gain(rows, {}, Work())
        self.assertEqual(width, 7)
        # Explicit maximum, trying all ordered subsets.
        from itertools import permutations
        truth = 0
        for x in range(128):
            best = 0
            for length in range(1, 4):
                for seq in permutations(rows, length):
                    reward = {}
                    for mask, v in seq:
                        for i in range(4):
                            if mask >> i & 1:
                                reward[i] = 1 if x >> (i if v else 4+i) & 1 else -1
                    best = max(best, sum(reward.values()) - length)
            truth += best
        self.assertEqual(total, truth)

    def test_interval(self):
        # A wide layer with both common predecessors and successors.
        n = 225
        edges = [(-i, 1) for i in range(2, n + 2)]
        edges += [(-n-2, i) for i in range(2, n + 2)]
        edges += [(-n-3, n+2), (-n-4, n+2)]
        result = Preparation(Groups(list(range(n+4)), edges)).certificate()
        self.assertFalse(result["certified"])
        self.assertIsNone(result["optimal_count"])
        self.assertEqual(result["legal"], 2**n + 5)
        self.assertEqual(result["regret"][0], "1")
        self.assertGreater(Fraction(result["regret"][1]), 1)

    def test_exact_comparator(self):
        rng = Random(209)
        for _ in range(64):
            n = rng.randint(1, 7)
            g = Groups(list(range(n)), [(-i, j) for i in range(1, n+1)
                                        for j in range(1, i) if rng.randrange(4) == 0])
            result = Preparation(g).certificate()
            costs = {}
            for x in bfs(g, 0):
                lengths = bfs(g, x)
                costs[x] = max(lengths[0], lengths[g.universe]), sum(lengths.values())
            best = min(total for _, total in costs.values())
            regret = {x: max(r, Fraction(total - best, len(costs)))
                      for x, (r, total) in costs.items()}
            low, high = map(Fraction, result["regret"])
            self.assertLessEqual(Fraction(result["uniform_lower"]), best)
            self.assertLessEqual(low, min(regret.values()))
            self.assertLessEqual(regret[result["mask"]], high)
            ties = [x for x, (r, _) in costs.items() if r == low]
            self.assertEqual(len(ties), result["endpoint_ties"])
            for x in ties:
                self.assertLessEqual(costs[x][1], result["direct_sum"] - result["guaranteed_saving"])
            if result["certified"]:
                self.assertEqual(min(regret.values()), low)
                self.assertEqual(result["optimal_count"], list(regret.values()).count(low))
