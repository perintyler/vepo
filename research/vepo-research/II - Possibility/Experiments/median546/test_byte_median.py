from itertools import product
from random import Random
from types import SimpleNamespace
import unittest

from attached_inverse import satisfies
from attached_rules import TRUE
from byte_median import MAPPING, PATH, variants
from occurrence_counts import frequency, with_zero, zero
from order_blocks import Work
from ordinal_diagram import compile_index
from preference_cores import certify, discover, soft
from reverse_counts import joints, tree


class MedianTests(unittest.TestCase):
    def test_exact_cells(self):
        rng = Random(546)
        w = Work()
        for j in range(150):
            n = rng.randint(3, 7)
            order = list(range(1, n+1))
            rng.shuffle(order)
            clauses = [tuple(i * rng.choice((-1, 1)) for i in
                             rng.sample(order, rng.randint(1, min(4, n))))
                       for _ in range(rng.randint(0, 14))]
            if not j:
                clauses = [(1, 2, 3), (3,)]
            worlds = [x for bits in product((False, True), repeat=n)
                      for x in [dict(zip(order, bits))] if all(satisfies(c, x) for c in clauses)]
            index = compile_index(set(order), clauses, order, w)
            self.assertEqual(index[0], len(worlds))
            if not worlds:
                continue
            bags, _ = tree(clauses, order, w)
            pairs = {tuple(sorted((order[i], order[h])))
                     for i, bag in enumerate(bags) for h in bag if i != h}
            counts = joints(clauses, order, index, w, pairs)
            for i in order:
                self.assertEqual(counts[i], sum(x[i] for x in worlds))
                self.assertEqual(frequency(len(worlds), counts, counts, i, TRUE), counts[i])
                self.assertEqual(frequency(len(worlds), counts, counts, i, -i), 0)
            for i, k in pairs:
                for a, b in product((i, -i), (k, -k)):
                    expected = sum(x[i] == (a > 0) and x[k] == (b > 0) for x in worlds)
                    self.assertEqual(frequency(len(worlds), counts, counts, a, b), expected)
            for (i, k), (a, b) in zero(pairs, clauses).items():
                expected = with_zero(counts[i], counts[k], len(worlds), a, b)
                self.assertEqual(counts[i, k], expected)

    def test_overlap_and_ties(self):
        hard = [(-1, -2), (-2, -3)]
        prefs = [[(i,)] for i in (1, 2, 3)]
        w = Work()
        groups = discover(hard, prefs, [0, 1, 2], w)
        for weights in ([2, 3, 2], [1, 1, 1]):
            self.assertIsNone(certify(hard, prefs, weights, groups, {1, 2, 3}, w))
        for bad in ([[0, 2]], [[0, 1], [1, 2]], [[0, 0]]):
            with self.assertRaises(ValueError):
                certify(hard, prefs, [2, 3, 2], bad, {1, 2, 3}, w)

    def test_optima(self):
        rng = Random(545)
        w = Work()
        proved = 0
        for _ in range(160):
            n = rng.randint(2, 7)
            ids = set(range(1, n+1))
            clauses = [tuple(-i for i in rng.sample(sorted(ids), rng.randint(2, min(4, n))))
                       for _ in range(rng.randrange(15))]
            prefs = [soft(TRUE, i, True) for i in sorted(ids)]
            weights = [rng.randint(1, 12) for _ in prefs]
            groups = discover(clauses, prefs, list(range(n)), w)
            result = certify(clauses, prefs, weights, groups, ids, w)
            if result is None:
                continue
            index, fixed, lost = result
            proved += 1
            costs = [sum(d for j, d in enumerate(weights) if not b[j])
                     for b in product([0, 1], repeat=n)
                     if all(any(not b[-i-1] for i in c) for c in clauses)]
            self.assertEqual(min(costs), sum(weights[j] for j in lost))
            self.assertEqual(index[0], costs.count(min(costs)))
        self.assertGreater(proved, 20)

    def test_changed_variant(self):
        root = "crates/vepo-project/src/lib.rs"
        stream = [(-2005, b"changed\n"), (2006, b"a\n"), (2007, b"b\n"), (2008, b"c\n")]
        atlas = SimpleNamespace(paths=[root, PATH], streams=[[(0, b"mod reconcile;\n")], stream],
                                rep={abs(i): abs(i) for i, _ in stream})
        with self.assertRaises(ValueError):
            variants(SimpleNamespace(mapping=MAPPING, atlas=atlas))


if __name__ == "__main__":
    unittest.main()
