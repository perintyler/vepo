from collections import defaultdict
from fractions import Fraction
from itertools import product
from random import Random
import unittest

from joint_plan import choose, frontier
from joint_profile import Lanes, analyze, models, root_costs
from spelling_cost import Work
from spelling_files import assemble


def enumerate_costs(pairs, values, first, flag=None, value=None):
    """Three bytes, tiny file cubes. Try both legal second probes."""
    groups = defaultdict(list)
    total = count = 0
    for x in range(1 << len(pairs)):
        if flag is not None and (x >> flag & 1) != value:
            continue
        count += 1
        keys = assemble(pairs, set(), x)
        if not keys:
            continue
        for word, row in values.items():
            weight = sum(a for i, a in row.items() if not i or i & x)
            total += weight * (3 if word in keys else 1)
            if word not in keys:
                d = frozenset(k for k in keys if k[first] == word[first])
                if d:
                    groups[word[first], d].append((word, weight))
    tail = 0
    for (_, d), queries in groups.items():
        tail += min(sum(w * (1 + any(k[j] == s[j] for k in d)) for s, w in queries)
                    for j in range(3) if j != first)
    return Fraction(total, count), Fraction(tail, count)


class JointPlanTest(unittest.TestCase):
    def test_conditional_roots(self):
        rng = Random(509)
        words = list(map(bytes, product(b"abc", repeat=3)))
        for _ in range(35):
            keys = rng.sample(words, 6)
            pairs = [tuple({s for s in keys if not rng.randrange(3)} for _ in range(2))
                     for _ in range(3)]
            values = {s: {0: 6, 1: rng.randrange(-2, 3), 2: rng.randrange(-2, 3),
                          4: rng.randrange(-2, 3)} for s in rng.sample(words, 10)}
            work = Work()
            for model in models(pairs, set(), values, work):
                for j, row in enumerate(root_costs(model, Lanes(3), 3, work)):
                    base, tail = enumerate_costs(pairs, values, j)
                    self.assertEqual(model.mandatory(), base)
                    self.assertEqual(row[0], 16*tail)
                    for i, b in product(range(3), range(2)):
                        _, tail = enumerate_costs(pairs, values, j, i, b)
                        self.assertEqual(row[2*i+1+b], 16*tail)

    def test_empty_and_extra_information(self):
        pairs = [(set(), {b"aaa"}), (set(), set())]
        weights = {b"aba": {0: 4, 1: -3}, b"aab": {0: 0, 2: 2}}
        work = Work()
        m, = models(pairs, set(), weights, work)
        self.assertEqual(m.mandatory(), 1)
        row = root_costs(m, Lanes(2), 1, work)[0]
        self.assertEqual(row, [6, 0, 12, 2, 8])
        self.assertEqual(analyze(pairs, set(), {}, work)[0], 0)
        with self.assertRaises(ValueError):
            root_costs(m, Lanes(2, 4), 1, work)
        with self.assertRaises(ValueError):
            root_costs(m, Lanes(2), 0, work)

    def test_lane_boundaries(self):
        lanes = Lanes(1, 5)
        a, b = 15 + (15 << 10), (15 << 5) + (15 << 10)
        self.assertEqual(lanes.unpack(lanes.minimum(a, b)), [0, 0, 15])

    def test_prices_and_corruption(self):
        gains = {1: [0, 0], 2: [7, 0], 3: [0, 4]}
        steps = [[0, 7, []], [1, 4, [[0, 3]]]]
        self.assertEqual(frontier(gains, steps, Work())[-1], (11, (0, 1)))
        roots = {n: [0, 0, 1, 1, 2] for n in gains}
        self.assertEqual(choose(gains, roots, (1,)),
                         (4, {1: (None, 0, 0), 2: (None, 0, 0), 3: (1, 1, 2)}))
        for bad in (steps[:1], [steps[0], [1, 4, [[1, 3]]]], [[0, 6, []]]):
            with self.assertRaises(ValueError):
                frontier(gains, bad, Work())
        # Greedy is exact on the triangle. The fractional upper bound is loose.
        with self.assertRaises(ValueError):
            frontier({1: [1, 1, 0], 2: [1, 0, 1], 3: [0, 1, 1]},
                     [[0, 2, []], [1, 1, [[0, 1]]]], Work())


if __name__ == "__main__":
    unittest.main()
