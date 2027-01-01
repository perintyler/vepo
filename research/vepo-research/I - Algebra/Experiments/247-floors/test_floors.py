import unittest

from floors import frontier, starts


class Floors(unittest.TestCase):
    def test_clipped(self):
        ps = [(-1,), (0,), (1,)]
        m = {(-1, 0): 1, (0, 1): 1, (1, 2): 1}
        w = dict(zip(m, [7, 2, 4]))
        self.assertEqual(starts(list(m), m, w), {0: 0, 1: 7, 2: 9})
        f, stats = frontier(ps, m, w, 1, trim=False)
        self.assertEqual((f[0].span, stats[3]), (13, 0))

    def test_alternative(self):
        ps = [(-1,), (-1, 0), (1,)]
        m = {(-1, 0): 1, (-1, 1): 2, (0, 1): 2, (1, 2): 3}
        w = dict(zip(m, [8, 3, 1, 1]))
        self.assertEqual(starts(list(m), m, w)[3], 1)
        self.assertEqual(frontier(ps, m, w, 3)[0][0].span, 4)

    def test_filtered(self):
        self.assertEqual(frontier([(-1,)], {(-1, 0): 1}, {(-1, 0): 0}, 0)[0], [])
