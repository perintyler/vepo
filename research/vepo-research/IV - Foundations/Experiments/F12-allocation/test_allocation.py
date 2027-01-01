"""Independent small checks via explicit enumeration of test subsets."""
from itertools import combinations, combinations_with_replacement
from unittest import TestCase, main

from allocation import compress, recruit, sequential, value
from capacity import bits, diagnose, plans


def binary_independent(columns, mask):
    span = {0}
    for x in bits(mask):
        v = columns[x.bit_length() - 1]
        if v in span:
            return False
        span |= {y ^ v for y in span}
    return True


class TestAllocation(TestCase):
    def test_union(self):
        for columns in combinations_with_replacement(range(1, 5), 5):
            def independent(m):
                return binary_independent(columns, m)
            family = {m for m in range(32) if independent(m)}
            for b in range(1, 4):
                feasible = plans(family, [1] * b)
                for weights in ([5, 3, 4, 1, 2], [1] * 5):
                    for avail in range(32):
                        blocks = sequential(weights, b, independent, avail)
                        self.assertTrue(set(blocks) <= family)
                        self.assertIn(sum(blocks), feasible)
                        self.assertEqual(sum(blocks) & ~avail, 0)
                        self.assertEqual(value(sum(blocks), weights),
                                         max(value(p, weights) for p in feasible if not p & ~avail))

    def test_rounds(self):
        for b in range(1, 5):
            for masks in ((7, 8), (1, 2, 4, 8), (3, 12), (15,)):
                legal = {m for m in range(16) if any(not m & ~g for g in masks)}
                for blocks in plans(legal, (1,) * b).values():
                    blocks = [wave[0] for wave in blocks]
                    # Restrict each probe to one block of this witness.
                    domain = {m for m in range(16) if any(not m & ~g for g in blocks)}
                    for k in range(1, b + 1):
                        weights = (1, 7, 3, 2)
                        pool, score, waves = compress(blocks, weights, k)
                        self.assertLessEqual(len(waves), k)
                        self.assertEqual(sum(map(len, waves)), b)
                        self.assertEqual(value(pool, weights), score)
                        if k <= 2:
                            candidates = [plans(domain, (b,))]
                            if k == 2:
                                candidates.extend(plans(domain, (i, b - i)) for i in range(1, b))
                            self.assertEqual(score, max(value(p, weights) for f in candidates for p in f))
                        for bad in [0, *bits(pool)]:
                            def observe(tests):
                                self.assertTrue(set(tests) <= domain)
                                return [int(bool(m & bad)) for m in tests]
                            self.assertEqual(diagnose(waves, observe), bad)

    def test_nonexchange(self):
        # Three rank-one classes. All codes are distinct and disjoint per class.
        for groups in (((1, 2, 4, 8, 16), (3, 12), (5, 10)),
                       ((1, 2, 4, 24), (8, 3, 20), (16, 5, 10))):
            codes = sum(groups, ())
            self.assertEqual(len(set(codes)), len(codes))
            self.assertTrue(all(0 < m < 32 for m in codes))
            self.assertTrue(all(not a & b for group in groups for a, b in combinations(group, 2)))
        self.assertGreater(sum(sorted(x.bit_count() for x in range(1, 32))[:8]), 10)

    def test_recruit(self):
        # Each of the four candidates has marginal availability one half.
        histories = [recruit([1] * 4, 1, lambda m: True, [(1, x), (1, 15 ^ x)], 2)
                     for x in (3, 5)]
        self.assertEqual(histories, [[(0, 1), (2, 2)], [(0, 1), (1, 2)]])
        with self.assertRaises(ValueError):
            compress([1, 1], [1], 2)


if __name__ == "__main__":
    main()
