import unittest

from triangular import price


class Triangular(unittest.TestCase):
    def test_square(self):
        p = price([1, 2, 7, 11], 3)
        self.assertEqual((p.worst, p.labels), (1, 2))

    def test_independent(self):
        p = price([1, 2, 5, 10], 3)
        self.assertEqual((p.worst, p.labels), (2, 4))

    def test_scope(self):
        self.assertEqual(price([], 0).worst, 0)
        with self.assertRaises(ValueError):
            price([1, 3], 2)
        with self.assertRaises(OverflowError):
            price([1, 3], 1, 0)
