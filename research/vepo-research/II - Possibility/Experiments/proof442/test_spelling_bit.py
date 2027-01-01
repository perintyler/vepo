from collections import Counter
from itertools import permutations, product
import unittest

from spelling_bit import interval_peak, optimum, static_layers, tables, trained
from spelling_cost import Work


class WorkloadBitTest(unittest.TestCase):
    def setUp(self):
        # The two profiles require opposite first bytes for early rejection.
        self.data = ({b"aa", b"z"}, {b"aa", b"bb", b"q"},
                     {2: Counter({b"ba": 3, b"aa": 1}), 1: Counter({b"q": 2})},
                     {2: Counter({b"ab": 5, b"aa": 1}), 1: Counter({b"z": 4})})

    def pairs(self, keys):
        for first in (0, 1):
            def probes(word):
                if len(word) == 1:
                    return int(any(len(s) == 1 for s in keys))
                return 1 + int(any(s[first] == word[first] for s in keys if len(s) == 2))
            yield tuple(sum(probes(s)*w for row in c.values() for s, w in row.items())
                        for c in self.data[2:])

    def test_ties_and_cardinality(self):
        old, new = self.data[:2]
        changes = sorted(old ^ new)
        expected = [[] for _ in range(4)]
        for flags in product((False, True), repeat=3):
            keys = old ^ {s for s, f in zip(changes, flags) if f}
            expected[sum(flags)].extend(self.pairs(keys))
        work = Work()
        mid = optimum(tables(self.data, 1, 1, work), work)
        self.assertEqual(mid, [min(map(sum, row)) for row in expected])
        for order in permutations(changes):
            for j in (0, 1):
                best, pairs = trained(self.data, order, j, work)
                self.assertEqual(best, [min(p[j] for p in row) for row in expected])
                for i, z in enumerate(pairs):
                    keys = old ^ set(order[:i])
                    self.assertEqual(z, min((p[j], p[1-j]) for p in self.pairs(keys)))
                edge, _, center = interval_peak(best, pairs, mid)
                for i, (p, q) in enumerate(pairs):
                    for t in range(6):
                        optimum_here = min((10-t)*w[j]+t*w[1-j] for w in expected[i])
                        self.assertLessEqual((10-t)*p+t*q-optimum_here, max(10*edge, 5*center))

    def test_empty_initial_projection(self):
        work = Work()
        t = tables(self.data, 9, 7, work)
        outside = t[1].curve()
        bound = optimum(t, work)
        sizes = static_layers(t[2], outside, bound, work, 2)
        self.assertEqual(sizes[0], 1)
        bound[-1] -= 1
        self.assertEqual(static_layers(t[2], outside, bound, work, 2), [0])

    def test_every_order_survives_own_bound(self):
        work = Work()
        t = tables(self.data, 9, 7, work)
        outside = t[1].curve()
        for order in permutations(sorted(self.data[0] ^ self.data[1])):
            bound = [min(9*x+7*y for x, y in self.pairs(self.data[0] ^ set(order[:k])))
                     for k in range(4)]
            sizes = static_layers(t[2], outside, bound, work, 2)
            self.assertEqual(len(sizes), 3)
            self.assertGreater(min(sizes), 0)
