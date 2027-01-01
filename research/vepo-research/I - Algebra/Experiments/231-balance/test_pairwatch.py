import unittest

from pairwatch import policy


class Balance(unittest.TestCase):
    def test_standard(self):
        p = policy([1, 2, 4, 14, 21, 35])
        self.assertEqual((p.pairs, len(p.cycles)), (9, 1))
        self.assertGreaterEqual(p.twice_saving(range(6)), 1)

    def test_parallel(self):
        p = policy([1, 2, 4, 8, 16])
        self.assertEqual((p.pairs, p.links, p.fixed), (10, 0, {}))

    def test_budget(self):
        with self.assertRaises(OverflowError):
            policy([1, 2, 5], 0)
