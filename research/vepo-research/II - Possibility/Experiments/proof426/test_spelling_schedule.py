from collections import Counter
from itertools import permutations, product as tuples
import random
import unittest

from spelling_cost import Dictionary, Work, subsets
from spelling_schedule import obstruction, product, replay


def brute(keys, profile, unread):
    if not keys or not unread:
        return 0
    return sum(profile.values()) + min(
        sum(brute({s for s in keys if s[i] == byte},
                  {s: w for s, w in profile.items() if s[i] == byte}, unread-{i})
            for byte in {s[i] for s in keys}) for i in unread)


class SpellingTest(unittest.TestCase):
    def test_adaptive_and_count_optima(self):
        rng = random.Random(426)
        for n in range(1, 5):
            words = list(map(bytes, tuples(b"ab", repeat=n)))
            for _ in range(8):
                old, new = (set(rng.sample(words, rng.randrange(min(3, len(words))+1)))
                            for _ in range(2))
                sample = Counter({s: rng.randrange(1, 6) for s in words if rng.randrange(2)})
                t = Dictionary(n, old, new, sample, Work())
                candidates = [[] for _ in range(1 + len(old ^ new))]
                for changes in subsets(t.optional):
                    keys = t.old ^ changes
                    selected = {x for x in words if keys & t.index.get(x, 0)}
                    z = brute(selected, sample, set(range(n)))
                    self.assertEqual(z, t.replay(keys))
                    candidates[changes.bit_count()].append(z)
                    _, root = t.choose(keys)
                    for s in map(bytes, tuples(b"ab\xff", repeat=n)):
                        hit, cost = t.lookup(keys, root, s)
                        self.assertEqual(hit, s in selected)
                        if hit:
                            self.assertEqual(cost, n)
                self.assertEqual(t.curve(), list(map(min, candidates)))

    def test_unseen_flag_and_empty_dictionary(self):
        t = Dictionary(2, {b"ab"}, {b"ba"}, Counter({b"aa": 1}), Work())
        self.assertEqual(t.curve(), [1, 0, 1])
        self.assertEqual(t.replay(0), 0)
        t = Dictionary(2, {b"aa"}, {b"ab", b"ba"}, {}, Work())
        self.assertEqual(t.curve(), [0]*4)
        self.assertEqual(t.lookup(t.new, t.choose(t.new)[1], b"ab"), (True, 2))

    def test_guard_and_malformed(self):
        keys = {bytes([97, i]) for i in range(24)}
        with self.assertRaises(OverflowError):
            Dictionary(2, set(), keys, {b"ab": 1}, Work())
        with self.assertRaises(ValueError):
            Dictionary(1, set(), {b"\xff"}, {}, Work())
        with self.assertRaises(ValueError):
            Dictionary(1, set(), {b"x"}, {b"x": -1}, Work())

    def test_order_and_relaxation(self):
        work = Work()
        tables = {n: Dictionary(n, {b"a"*n}, {b"b"*n},
                                {b"a"*n: 3, b"c"*n: 2}, work) for n in (1, 2, 3)}
        curves = {k: t.curve() for k, t in tables.items()}
        best = product(curves, (), work)
        keys = [s for t in tables.values() for s, b in t.index.items() if b & t.optional]
        peak = min(max(replay(tables, q, best)) for q in permutations(keys))
        self.assertNotEqual(obstruction(tables, curves, best, peak, work, (1, 2), 2, 2)[-1], 0)
        with self.assertRaises(ValueError):
            replay(tables, keys[:-1], best)
        with self.assertRaises(ValueError):
            replay(tables, keys + keys, best)
