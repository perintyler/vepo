import unittest

from cutprice import Meter, optimize


class CutPrice(unittest.TestCase):
    def test_pair(self):
        args = ([1, 2, 5, 10], "AABB", range(4))
        self.assertEqual(optimize(*args, block=1).price, 2)
        self.assertEqual(optimize(*args, block=2).price, 1)
        self.assertEqual(optimize(*args).price, 1)
        with self.assertRaises(OverflowError):
            optimize(*args, limit=1)

    def test_local(self):
        m = Meter([1, 3], "AA")
        self.assertEqual(m.advance(0, 0, m.empty, 0), (0, (0,), 0))
        with self.assertRaises(ValueError):
            m.advance(0, 0, m.empty, 1)

    def test_empty(self):
        self.assertEqual(optimize([], [], ()).price, 0)
