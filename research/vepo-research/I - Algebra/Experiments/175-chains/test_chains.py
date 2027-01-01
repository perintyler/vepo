import unittest

from chains import frontier


class Chains(unittest.TestCase):
    def test_equal_time(self):
        z = frontier([0, 0, 1, 1], [(0, 2)])
        self.assertEqual((z.ties, z.best), (2, 4))
        self.assertEqual(z.at(2), (1, 2, 7, 11))
        with self.assertRaises(ValueError):
            z.at(1)
        for t, e in [([1, 0], []), ([0, 0], [(0, 1)]), ([1]*3, [])]:
            with self.assertRaises(ValueError):
                frontier(t, e)

    def test_interpolate(self):
        z = frontier(range(8), [])
        self.assertTrue(z.exact)
        self.assertEqual(z.best, 16)
        for q in range(17):
            d = z.at(q)
            self.assertEqual(sum(x.bit_count() for x in d), 36-q)
            for j, v in enumerate(d):
                for i in range(j):
                    if v >> i & 1:
                        self.assertFalse(d[i] & ~v)

    def test_resource(self):
        with self.assertRaises(OverflowError):
            frontier(range(8), [], budget=5)
        self.assertFalse(frontier(range(8), [], beam=1).exact)
        self.assertEqual(frontier([], []).at(0), ())
