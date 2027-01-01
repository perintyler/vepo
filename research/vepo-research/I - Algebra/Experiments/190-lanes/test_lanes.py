import unittest
from lanes import Registers, balance


class LaneTests(unittest.TestCase):
    def test_chain(self):
        d = [1, 3, 7, 15]
        z = Registers(d, 15, [3, 12], bits=2)
        self.assertEqual(z.decode(z.merge(z.encode(3), z.encode(7))), 7)
        with self.assertRaises(ValueError):
            Registers(d, 15, [15], bits=2)

    def test_balance(self):
        d = [1 << i for i in range(8)]
        split, sizes = balance(d, 255, 2)
        self.assertEqual(sizes, (16, 16))
        self.assertEqual(sum(split), 255)

    def test_reject(self):
        with self.assertRaises(ValueError):
            Registers([1], 1, [1, 1])
        with self.assertRaises(ValueError):
            Registers([1], 1, [1]).merge([0], [2])
