import unittest

from sweeps import Sweep


class Sweeps(unittest.TestCase):
    def test_boolean(self):
        m = Sweep([0, 1], int.__le__, 2)
        self.assertEqual(m.flags, ((0, 0), (1, 0), (1, 1)))
        self.assertEqual(m.determinant(), -1)
        self.assertEqual(m.transform((1, 2, 3)), (3, 5, 6))
        self.assertEqual(m.transform((3, 5, 6), True), (1, 2, 3))

    def test_chain(self):
        m = Sweep(range(3), int.__le__, 3)
        self.assertEqual(m.determinant(), 0)
        with self.assertRaises(ValueError):
            m.transform([1]*len(m.flags), True)

    def test_weighted(self):
        s = Sweep(range(2), int.__le__, 2, [[2, 3], [5, 7]])
        self.assertEqual(s.transform([1, 0, 0]), (10, 14, 21))
        self.assertEqual(s.transform([10, 14, 21], True), (1, 0, 0))
