import unittest
from forced import capacity


class Forced(unittest.TestCase):
    def test_chain(self):
        c = capacity([1]*5, [1, 3, 7, 15, 31])
        self.assertEqual([n for n, _ in c.plans], [2**i+5-i for i in range(6)])
        self.assertEqual(c.width, 2)

    def test_independent(self):
        c = capacity([2, 2], [1, 2])
        self.assertEqual([n for n, _ in c.plans], [4, 6, 8, 12, 16])
        self.assertEqual(c.width, 1)
        self.assertEqual(capacity([], []).plans, ((1, ()),))

    def test_bounds(self):
        with self.assertRaises(ValueError):
            capacity([1, 1, 1], [1, 3, 6])
        with self.assertRaises(OverflowError):
            capacity([4], [1], budget=1)
