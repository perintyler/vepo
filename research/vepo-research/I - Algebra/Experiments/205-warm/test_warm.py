import unittest

from warm import Warm


class Assisted(unittest.TestCase):
    def test_chain(self):
        # Three sender jobs interleaved with two receiver jobs.
        h = Warm((1, 3, 7, 15, 31), 21)
        self.assertEqual((len(h.keys), len(h.groups)), (4, 2))
        for i, y in enumerate([0, 2, 10]):
            a = h.encode([0, 1, 5][i])
            b = h.encode([1, 5, 21][i])
            self.assertEqual(h.merge(a, b, y), b)

    def test_star(self):
        h = Warm((1, 2, 4, 15), 7)
        self.assertEqual(len(h.groups), 8)
        self.assertTrue(h.permits(h.merge(h.encode(1), h.encode(6), 0), 0, 8))

    def test_bounds(self):
        self.assertRaises(OverflowError, Warm, (1, 3), 1, 0)
        self.assertRaises(ValueError, Warm, (1,), 2)
