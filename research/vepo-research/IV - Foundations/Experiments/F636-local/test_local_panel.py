import unittest
from itertools import combinations, product

from local_panel import count, request, decode, Recovery


def ids(n):
    return tuple(f"{i:064x}" for i in range(n))


class PanelTests(unittest.TestCase):
    def test_binary(self):
        for n, size, expected in ((5, 7, 56), (6, 9, 135)):
            history = ids(n)
            pairs = request(history, degree=1, max_pairs=size)
            yes = 0
            for obs in product(range(2), repeat=size):
                valid = []
                for g in range(1, n):
                    bad = tuple((a, b) for (a, b), x in zip(pairs, obs)
                                if x != (a < history[g] <= b))
                    if len(set().union(*bad)) == 2 * len(bad):
                        gaps = tuple(int(i == g) for i in range(1, n))
                        valid.append(Recovery(gaps, bad))
                self.assertLessEqual(len(valid), 1)
                result = decode(history, obs, labels=1, degree=1, max_work=32 * (n + size))
                self.assertEqual(result, valid[0] if valid else None)
                yes += result is not None
            self.assertEqual(yes, expected)

    def test_all_boundaries(self):
        for d in range(1, 5):
            for n in range(4 * d + 1, 4 * d + 6):
                h = ids(n)
                size = ((2 * d + 1) * (n - 1) + 1) // 2
                size += d if n == 4 * d + 1 else int(n == 4 * d + 2)
                self.assertEqual(count(h, d), size)
                pairs = request(h, degree=d, max_pairs=size)
                self.assertEqual(len(set(pairs)), size)
                self.assertEqual(len(pairs), size)
                self.assertTrue(all(a < b for a, b in pairs))
                adj = {a: set() for a in h}
                for a, b in pairs:
                    adj[a].add(b)
                    adj[b].add(a)
                for a, b in combinations(range(1, n), 2):
                    segment = set(h[a:b])
                    self.assertTrue(any(len(row - segment if i in segment else row & segment)
                                        > 2 * d for i, row in adj.items()))

    def test_wide_and_shared(self):
        for d in (1, 2, 3):
            for n in range(4 * d + 1, 4 * d + 6):
                h = ids(n)
                labels = 131
                values = {x: sum(1 << j for j in range(labels) if j % (n - 1) < i)
                          for i, x in enumerate(h)}
                pairs = request(h, degree=d, max_pairs=200)
                bad = tuple(e for e in pairs if h[2] in e)[:d]
                self.assertEqual(len(bad), d)
                obs = tuple(values[a] ^ values[b] ^ (((1 << 130) | 1) if (a, b) in bad else 0)
                            for a, b in pairs)
                result = decode(h, obs, degree=d, labels=labels, max_work=96 * (n + len(obs)))
                self.assertEqual(result.discrepancies, bad)
                self.assertEqual(result.gap_masks,
                                 tuple(values[a] ^ values[b] for a, b in zip(h, h[1:])))

    def test_separate_fits_do_not_imply_joint_fit(self):
        h = ids(5)
        pairs = request(h, degree=1, max_pairs=7)
        values = dict(zip(h, (0, 0, 1, 3, 3)))
        change = {(h[0], h[1]): 1, (h[0], h[2]): 2}
        obs = tuple(values[a] ^ values[b] ^ change.get((a, b), 0) for a, b in pairs)
        self.assertIsNone(decode(h, obs, degree=1, labels=2, max_work=384))
        for j in range(2):
            self.assertIsNotNone(decode(h, tuple((x >> j) & 1 for x in obs),
                                        degree=1, labels=1, max_work=384))

    def test_shape(self):
        for h, d, budget in ((ids(4), 1, 7), (ids(5), True, 7), (ids(5), 0, 7),
                             (ids(5), 1, 6), (ids(5), 1, True), (ids(5) + ids(1), 1, 10)):
            with self.assertRaises(ValueError):
                request(h, degree=d, max_pairs=budget)
        for obs in ((), (True,) * 7, (2,) * 7, (-1,) * 7, [1] * 7):
            with self.assertRaises(ValueError):
                decode(ids(5), obs, degree=1, labels=1, max_work=384)
        for labels, budget in ((0, 384), (1, 383), (65, 767), (True, 384), (1, False)):
            with self.assertRaises(ValueError):
                decode(ids(5), (0,) * 7, degree=1, labels=labels, max_work=budget)
