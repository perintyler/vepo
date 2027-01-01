import unittest

from brackets import Prices, optimize


class Brackets(unittest.TestCase):
    def test_counts(self):
        p = Prices((1, 2, 7))
        self.assertEqual(p(3), (2, 4, 4))
        self.assertEqual(p(4), (2, 2, 2))
        self.assertEqual(p(7), (1, 1, 1))

    def test_plain(self):
        z, _, _ = optimize(range(6), 3, lambda x: 1)
        self.assertEqual(z[:2], (5, 1))
        z, _, calls = optimize(range(8), 3, lambda x: 2)
        self.assertEqual((z.entries, calls), (28, 7))

    def test_bad(self):
        self.assertRaises(ValueError, optimize, range(5), 2, int.bit_count)
        self.assertRaises(OverflowError, optimize, range(5), 3, int.bit_count, 0)
        self.assertRaises(ValueError, optimize, (1, 1), 2, int.bit_count)
