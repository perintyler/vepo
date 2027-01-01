import unittest

from asymmetric import LEVELS, optimize


class Asymmetric(unittest.TestCase):
    def test_static(self):
        rows = (13, 6, 5, 15)
        costs = [(i, j, 1) for i, r in enumerate(rows) for j in range(4) if not r >> j & 1]
        self.assertEqual(optimize(4, costs, "static").cost, 0)
        self.assertGreater(optimize(4, costs).cost, 0)

    def test_chain(self):
        costs = [(i, j, 1) for i in range(3) for j in range(i+1, 3)]
        self.assertEqual(optimize(3, costs, "groups").cost, 1)
        z = optimize(3, costs)
        self.assertEqual((z.cost, z.template, z.rows()), (0, LEVELS, LEVELS))
        masks = z.masks()
        for a in range(8):
            for b in range(8):
                self.assertEqual(masks[z.report(a|b)], masks[z.report(a)] | masks[z.report(b)])

    def test_validation(self):
        with self.assertRaises(OverflowError):
            optimize(4, [], budget=1)
        with self.assertRaises(ValueError):
            optimize(2, [(0, 1, -1)])
