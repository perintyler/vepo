import unittest

from obstruct import optimize


class Obstructions(unittest.TestCase):
    def test_height(self):
        d = (1, 2, 5, 10)
        self.assertIsNone(optimize(d, 3, 1, height=3)[0])
        self.assertEqual(optimize(d, 3, 1)[0].height, 4)
        self.assertEqual(optimize(d, 3, 2)[0].loss, 0)

    def test_zero(self):
        self.assertEqual(optimize([], 0, 0)[0].price, 0)
        self.assertIsNone(optimize([1, 3], 1, 0)[0])

    def test_budget(self):
        self.assertFalse(optimize([1, 2, 5, 10], 3, 1, limit=1)[2])
