import unittest
from spare import closed, witness


class Spare(unittest.TestCase):
    def test_two(self):
        a = {(0, 1): 1, (1, 0): 1}
        b = {(0, 0): 2}
        self.assertEqual(closed(2, 4, a), closed(2, 4, b))
        self.assertEqual(witness(2, 4, a, b)[0], 3)
        self.assertIsNone(witness(2, 1, a, b))

    def test_three(self):
        a = {(i, (i+1) % 3): 1 for i in range(3)}
        b = {(v, u): 1 for u, v in a}
        self.assertIsNone(witness(3, 3, a, b, False))
        self.assertEqual(witness(3, 3, a, b)[0], 4)

    def test_uniform(self):
        a = {(i, j): 2 for i in range(4) for j in range(4) if i != j}
        b = {(0, 0): 19}
        self.assertEqual(closed(4, 3, a), closed(4, 3, b))
        self.assertEqual(witness(4, 3, a, b)[0], 5)
