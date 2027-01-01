import unittest
from itertools import combinations
from math import gcd
from random import Random

from grid import GridDispatch


class GridTest(unittest.TestCase):
    def test_composite(self):
        enc = GridDispatch(36, 12)
        word = enc.encode([0, 15])
        pool = GridDispatch(36, 12).decode(word)
        self.assertEqual(word, "000101101100")
        self.assertTrue(all(gcd(x, 6) > 1 for x in pool.normal))
        self.assertEqual(set(pool), {0, 3, 12, 15, 24, 27})

    def test_tail(self):
        enc = GridDispatch(38, 12)
        rng = Random(39)
        for points in combinations(range(38), 2):
            pool = enc.decode(enc.encode(iter(points)))
            self.assertTrue(set(points) <= set(pool))
            self.assertLessEqual(len(set(pool)), pool.bound)
            self.assertLessEqual(pool.bound, 8)
            self.assertIn(pool.sample(rng.randrange), pool)
        self.assertEqual(enc.encode([5, 5]), enc.encode([5]))

    def test_fallback(self):
        enc = GridDispatch(36, 12)
        for points in ([], range(6), range(13)):
            self.assertEqual(set(enc.decode(enc.encode(points))), set(range(36)))
        self.assertEqual(len(enc.decode(enc.encode(range(4))).normal), 4)

    def test_bad_words(self):
        for args in [(0, 2), (5, False), (1, -1)]:
            with self.assertRaises(ValueError):
                GridDispatch(*args)
        enc = GridDispatch(36, 12)
        for word in ["", "1", "a" * 12, "1" * 12, "0" * 11 + "1", None]:
            with self.assertRaises(ValueError):
                enc.decode(word)
        for ids in ([0, False], [-1], [36], [*range(14), 36]):
            with self.assertRaises(ValueError):
                enc.encode(ids)
