import unittest

from rechain import chain


class Chains(unittest.TestCase):
    def test_parallel(self):
        # One switch of owner in this order, two forced messages.
        self.assertEqual(chain([1, 3, 5, 15], "AABB", range(4)).price, 2)

    def test_group(self):
        d = [1, 2, 5, 10]
        self.assertEqual(chain(d, "AABB", range(4)).price, 2)
        self.assertEqual(chain(d, "AABB", (0, 1, 3, 2)).price, 1)

    def test_illegal(self):
        with self.assertRaises(ValueError):
            chain([1, 3], "AB", (1, 0))
