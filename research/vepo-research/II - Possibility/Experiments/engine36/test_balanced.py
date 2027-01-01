import random
import unittest
from itertools import product

from balanced import balanced
from bands import Band


def score(gains, mask):
    return sum(x for i, x in enumerate(gains) if mask >> i & 1)


def legal(mask, rules, off):
    return not mask & off and all(
        not mask >> (-a - 1) & 1 or mask >> (b - 1) & 1 for a, b in rules
    )


def oracle(gains, rules, minimum, off):
    # For each pair of endpoints enumerate the whole interval, checking
    # legality in both orientations directly without finding components.
    best = 0
    for states in product(range(3), repeat=len(gains)):
        low = sum(1 << i for i, t in enumerate(states) if t == 2)
        free = sum(1 << i for i, t in enumerate(states) if t == 1)
        if not legal(low, rules, off) or not legal(low | free, rules, off):
            continue
        count = 0
        x = free
        while True:
            points = (low | x, low | (free ^ x))
            if all(legal(y, rules, off) and score(gains, y) >= minimum for y in points):
                count += 1
            if not x:
                break
            x = (x - 1) & free
        best = max(best, count)
    return best


class BalancedTests(unittest.TestCase):
    def test_exact_band(self):
        for weights in [[], [0], [0, 0, 0], [5, 0, 2, 5, 1], [1, 7, 3, 6]]:
            for t in range(-1, sum(weights) + 2):
                ix = Band(weights, t)
                want = {x for x in range(1 << len(weights))
                        if t <= score(weights, x) <= sum(weights) - t}
                self.assertEqual({ix.decode(i) for i in range(ix.count)}, want)
                for x in want:
                    i = ix.encode(x)
                    self.assertEqual(ix.decode(i), x)
                    self.assertEqual(ix.decode(ix.count - 1 - i) ^ x, (1 << len(weights)) - 1)
                with self.assertRaises(IndexError):
                    ix.decode(ix.count)

    def test_ties_and_pins(self):
        family = balanced([1, -1], [(-1, 2)], 0)
        self.assertEqual(family.controls, (3,))
        self.assertEqual({family.decode(0), family.decode(1)}, {0, 3})
        with self.assertRaises(ValueError):
            family.encode(1)
        self.assertEqual(balanced([2, 2], [(-1, 2)], 2).count, 2)
        self.assertEqual(balanced([0, 2, 2], [], 2).count, 4)
        pinned = balanced([1, 2, 3], [(-1, 2), (-2, 3)], 0, off=4)
        self.assertEqual((pinned.count, pinned.decode(0)), (1, 0))
        with self.assertRaises(ValueError):
            pinned.encode(1)

    def test_empty_and_gap(self):
        self.assertIsNone(balanced([-1], [], 1))
        self.assertEqual(balanced([], [], 0).encode(0), 0)
        self.assertEqual(balanced([3, 1], [], 2).count, 2)
        family = balanced([2, 2], [], 2)
        self.assertEqual(family.count, 2)
        with self.assertRaises(ValueError):
            family.encode(0)

    def test_invalid_and_bounded(self):
        with self.assertRaises(ValueError):
            balanced([1, 2, 3], [(-1, 2, 3)], 1)
        self.assertEqual(balanced([1, 2, 3], [(-1, 2), (-1, 2, 3)], 2).count, 4)
        with self.assertRaises(ValueError):
            balanced([1], [], 0, off=2)
        with self.assertRaises(ValueError):
            Band([-1], 0)
        with self.assertRaises(OverflowError):
            Band([100_001], 0)
        with self.assertRaises(OverflowError):
            balanced([1] * 30, [(-i, j) for i in range(1, 16) for j in range(16, 31)], 0)

    def test_beyond_enumeration(self):
        menu = balanced([0] * 160, [], 0)
        self.assertEqual(menu.count, 1 << 160)
        rank = 10 ** 30
        self.assertEqual(menu.encode(menu.decode(rank)), rank)

    def test_generated(self):
        rng = random.Random(3601)
        for _ in range(96):
            n = rng.randrange(8)
            g = [rng.randrange(-5, 6) for _ in range(n)]
            rules = [(-i, j) for i in range(1, n + 1) for j in range(1, n + 1)
                     if i != j and not rng.randrange(6)]
            t = rng.randrange(-5, 12)
            off = rng.randrange(1 << n) if rng.randrange(3) == 0 else 0
            family = balanced(g, rules, t, off=off)
            expected = oracle(g, rules, t, off)
            self.assertEqual(family.count if family else 0, expected)
            if family is None:
                continue
            masks = set()
            for j in range(expected):
                x = family.decode(j)
                self.assertTrue(legal(x, rules, off))
                self.assertGreaterEqual(score(g, x), t)
                self.assertEqual(family.encode(x), j)
                masks.add(x)
            self.assertEqual(len(masks), expected)
            for i in range(n):
                hits = sum(x >> i & 1 for x in masks)
                self.assertIn(2 * hits, (0, expected, 2 * expected))


if __name__ == "__main__":
    unittest.main()
