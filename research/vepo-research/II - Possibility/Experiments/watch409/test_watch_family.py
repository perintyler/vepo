import unittest
from collections import Counter
from itertools import permutations, product

from watch_family import NAMES, SPLIT, factors, minimum, rust, synthesize
from watch_tree import Budget, build, certify, check_tree, lower, walk


class WatchTests(unittest.TestCase):
    def test_default_reject_and_all_byte_labels(self):
        words = (b"xy", b"xz", b"yz")
        tree = build(words, {b"zz": 3}, Budget())
        for pair in product(b"xyz/\xff", repeat=2):
            key = bytes(pair)
            n, hit = walk(tree, key)
            self.assertEqual(hit, key in words)
            if hit:
                self.assertEqual(n, len(key))

    def test_reject_bad_tree(self):
        for tree in (True, (0, {}), (1, {97: True}), (0, {97: True, 98: True})):
            with self.assertRaises(ValueError):
                check_tree([b"a"], tree, {0})

    def test_bound_and_limit(self):
        words = (b"000",)
        for weights in product(range(1, 4), repeat=3):
            counts = dict(zip((b"110", b"101", b"011"), weights, strict=True))
            oracle = min(sum(w * next(j for j, i in enumerate(order, 1) if s[i] == 49)
                             for s, w in counts.items()) for order in permutations(range(3)))
            self.assertEqual(lower(words, counts, Budget()), oracle)
        hard = {b"1000": 1, b"0100": 1, b"0010": 1, b"0001": 1}
        lb = lower((b"0000",), hard, Budget())
        self.assertEqual(lb, 9)
        with self.assertRaises(ValueError):
            certify((b"0000",), [(0, hard, lb)], Budget())

    def test_pairwise_sharing_insufficient(self):
        words = (b"000",)
        rows = []
        for i, s in enumerate((b"110", b"101", b"011")):
            rows.append((i, Counter([b"110", b"101", b"011", s]), 5))
        for i in range(3):
            self.assertIsNotNone(certify(words, rows[:i]+rows[i+1:], Budget()))
        self.assertIsNone(certify(words, rows, Budget()))

    def test_earlier_switch_can_change_tree(self):
        words = (b"00",)
        rows = [(0, {b"01": 2, b"10": 1}, 4), (2, {b"10": 1}, 1)]
        self.assertEqual(set(minimum(words, rows, 2, Budget())), {2})

    def test_prefix_dependency_and_sum(self):
        inputs = {b"a/b": 1}
        data = list(factors(["a", "b"], inputs, Budget()))
        row, = [r for r in data if r[0] == (2, 1) and r[2] == 1 << 7]
        self.assertEqual({x: cost for x, _, cost in row[-1]}, {0: 1, 4: 0})
        plans, stats = synthesize(["a", "b"], inputs)
        # First costs one if its dictionary is nonempty. Last costs one
        # on a first miss when the last dictionary is nonempty.
        self.assertEqual(stats["total"], 384 + 192)
        self.assertIn("pub fn watch", rust(plans))

    def test_wide_guard(self):
        with self.assertRaises(OverflowError):
            list(factors(NAMES, {"/".join(NAMES).encode(): 1}, Budget()))

    def test_reference_mask(self):
        self.assertEqual(SPLIT.bit_count(), 52)
        self.assertEqual(SPLIT >> 85, 0)
        self.assertTrue(SPLIT & 1)
