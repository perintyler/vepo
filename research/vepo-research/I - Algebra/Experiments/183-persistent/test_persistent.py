import unittest

from persistent import optimize


class Persistent(unittest.TestCase):
    def test_first_bit(self):
        a = optimize([3, 12], [1, 3, 7, 4], 6)
        self.assertEqual((a.keep, a.gain, a.size), (4, 7, 6))
        self.assertEqual(a.bypass(a.merge(a.label(4, 0), a.label(3, 2))), 7)

    def test_single(self):
        a = optimize([1, 2, 4], [1, 2, 3], 8)
        self.assertEqual((a.keep, a.gain), (7, 6))

    def test_reject(self):
        with self.assertRaises(ValueError):
            optimize([3, 12], [1]*4, 3)
        with self.assertRaises(OverflowError):
            optimize([3, 12], [1]*4, 8, budget=1)
        with self.assertRaises(ValueError):
            optimize([3], [1, 1], 2).label(1, 1)
