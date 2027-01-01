import unittest

from cutcurve import check


class Checker(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(check([], {}, {}, 0, [])[0], ())
        self.assertIsNone(check([], {}, {}, 0, [()])[0])
        self.assertIsNone(check([], {}, {}, 1, [])[0])

    def test_uncovered(self):
        ps = [(-1,), (-1,), (0, 1), (2,)]
        m = {(-1, 0): 1, (-1, 1): 2, (0, 2): 2, (1, 2): 1, (2, 3): 3}
        w = dict(zip(m, [8, 9, 3, 1, 4]))
        a, b = (0, 2, 3), (1, 2, 3)
        self.assertEqual(check(ps, m, w, 3, [a])[0], b)
        self.assertEqual(check(ps, m, w, 3, [b])[0], a)
        self.assertIsNone(check(ps, m, w, 3, [a, b, a])[0])
        with self.assertRaises(ValueError):
            check(ps, m, w, 3, [(2, 3)])
        with self.assertRaises(OverflowError):
            check(ps, m, w, 3, [], limit=0)

    def test_zero(self):
        g = [(-1,)], {(-1, 0): 0}, {(-1, 0): 0}
        self.assertEqual(check(*g, 0, [])[0], (0,))
        self.assertIsNone(check(*g, 0, [(0,)])[0])
        with self.assertRaises(ValueError):
            check(*g, 1, [(0,)])
