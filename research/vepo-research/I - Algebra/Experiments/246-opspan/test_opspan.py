import unittest

from opspan import frontier


class Weighted(unittest.TestCase):
    def test_erased(self):
        ps = [(-1,), (0,), (1,)]
        m = {(-1, 0): 1, (0, 1): 2, (1, 2): 2}
        w = dict(zip(m, [8, 3, 5]))
        f, stats = frontier(ps, m, w, 3)
        self.assertEqual((f[0].work, f[0].span), (16, 8))
        self.assertEqual(stats[-1], 1)
        w[1, 2] = 6
        self.assertEqual(frontier(ps, m, w, 3)[0][0].span, 9)

    def test_bad(self):
        with self.assertRaises(ValueError):
            frontier([(-1,)], {(-1, 0): 1}, {(-1, 0): -1}, 1)

    def test_empty(self):
        self.assertEqual(frontier([], {}, {}, 0)[0][0].span, 0)
