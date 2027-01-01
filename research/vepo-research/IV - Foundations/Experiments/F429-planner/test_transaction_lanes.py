import unittest
from itertools import combinations
from random import Random

from transaction_lanes import lane_count, rank_lanes, split_lanes


def observe(groups):
    masks = [0] * sum(map(len, groups))
    for group in groups:
        for x in group:
            for y in group:
                if x != y:
                    masks[x] |= 1 << ((x ^ y).bit_length() - 1)
    return tuple(masks)


class PlacementTests(unittest.TestCase):
    def check_groups(self, groups):
        d = len(groups[0])
        masks = observe(groups)
        lanes = split_lanes(d, masks)
        batches = []
        peers = {x: g for g in groups for x in g}

        def query(active, both):
            self.assertEqual(both, len(active) > 2 * len(groups))
            batches.append(len(active))
            live = set(active)
            return tuple(int(any(y < x and y in live for y in peers[x])) |
                         (2 if both and any(y > x and y in live for y in peers[x]) else 0)
                         for x in active)

        ranks = rank_lanes(len(masks), d, query)
        self.assertEqual(batches, [len(groups) * k for k in range(d, 1, -2)])
        for group in groups:
            self.assertEqual(len({lanes[x] for x in group}), d)
            self.assertEqual([ranks[x] for x in sorted(group)], list(range(d)))
        self.assertTrue(all(0 <= lane < lane_count(d) for lane in lanes))

    def test_all_two_group_splits(self):
        for d in range(2, 8):
            sites = set(range(2 * d))
            for rest in combinations(range(1, 2 * d), d - 1):
                left = (0, *rest)
                self.check_groups([left, sorted(sites.difference(left))])

    def test_widths_and_partitions(self):
        rng = Random(429)
        for d, width in enumerate((2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64), 2):
            self.assertEqual(lane_count(d), width)
            sites = list(range(5 * d))
            for _ in range(12):
                rng.shuffle(sites)
                self.check_groups([sites[i:i+d] for i in range(0, len(sites), d)])

    def test_paths_do_not_determine_rank(self):
        a = [(0, 1, 4, 8), (2, 5, 9, 10), (3, 6, 7, 11)]
        b = [(0, 1, 5, 8), (2, 4, 9, 10), (3, 6, 7, 11)]
        self.assertEqual(observe(a), observe(b))
        self.assertNotEqual(a[0].index(4), b[1].index(4))
        for groups in (a, b):
            self.check_groups(groups)

    def test_local_checks_do_not_certify_a_partition(self):
        masks = (9, 5, 5, 9, 4, 2, 3, 3, 8, 2, 3, 3)
        self.assertEqual(len(split_lanes(3, masks)), 12)
        top = [x for x, m in enumerate(masks) if m & 8]
        self.assertEqual(top, [0, 3, 8])
        self.assertFalse(masks[0] & (1 << ((0 ^ 3).bit_length() - 1)))

    def test_bad_inputs(self):
        for d in (1, 13, False, 4.0):
            with self.assertRaises(ValueError):
                lane_count(d)
        for masks in ([], (), (1,), (True, 1), (-1, 1), (0, 1), (2, 1),
                      (3, 1, 1, 1), (1, 1, 1, 1, 2, 2)):
            with self.assertRaises(ValueError):
                split_lanes(2, masks)
        with self.assertRaises(ValueError):
            split_lanes(3, (1, 1, 2))
        with self.assertRaises(ValueError):
            rank_lanes(5, 3, None)
        for replies in ((1,), (2, 1, 1), (0, 1, 2), (True, 2, 3), [2, 3, 1]):
            with self.assertRaises(ValueError):
                rank_lanes(3, 3, lambda *_: replies)
