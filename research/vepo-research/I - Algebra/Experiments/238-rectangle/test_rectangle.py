import unittest

from rectangle import one


class Rectangle(unittest.TestCase):
    def test_shared(self):
        self.assertEqual(one([1, 2, 7, 11], [0, 0, 1, 1]).height, 2)
        self.assertEqual(one([1, 2, 5, 10], [0, 0, 1, 1]).height, 4)

    def test_ladder(self):
        self.assertIsNone(one([1, 3, 5, 15], [0, 0, 1, 1]))

    def test_none(self):
        self.assertEqual(one([], []).height, 0)
        with self.assertRaises(ValueError):
            one([1, 3], [1, 0])
