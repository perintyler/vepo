import unittest

from offsets import curve


class Offset(unittest.TestCase):
    def test_base(self):
        self.assertEqual(curve([], {}, {})[0], ((0, 0),))
        self.assertEqual(curve([()], {}, {})[0], ())

    def test_empty_jobs(self):
        ps = [(-1,), (0,), (1,)]
        m = {(-1, 0): 1, (0, 1): 0, (1, 2): 1}
        w = dict(zip(m, [4, 10, 5]))
        self.assertEqual(curve(ps, m, w)[0], ((19, 10),))
        self.assertEqual(curve(ps, m, w, clip=False)[0], ((19, 10),))

    def test_portfolio(self):
        ps = [(-1,), (-1,), (0, 1), (2,)]
        m = {(-1, 0): 1, (-1, 1): 2, (0, 2): 2, (1, 2): 1, (2, 3): 3}
        w = dict(zip(m, [8, 9, 3, 1, 4]))
        self.assertEqual(curve(ps, m, w)[0], ((14, 13), (15, 12)))
        with self.assertRaises(OverflowError):
            curve(ps, m, w, keys=0)
