"""Measurement completeness over finite alphabets."""

import unittest

from palette import collision, rows


class PaletteTests(unittest.TestCase):
    def test_cross(self):
        p = [0, 0, 1, 1]
        strong = [(0, 2), (1, 3)]
        weak = [(0, 3), (1, 2)]
        self.assertIsNone(collision(p, strong, weak, 3))
        x, y = collision(p, strong, weak, 4)
        self.assertEqual(x[0], x[1])
        self.assertNotEqual(y[0], y[1])

    def test_two_rows(self):
        self.assertIsNone(rows(3, [(0, 1), (1, 2)], 3))
        self.assertIsNotNone(rows(3, [(0, 1), (1, 2)], 4))
        self.assertIsNotNone(rows(2, [(1, 0)], 3))
        self.assertIsNone(rows(2, [(0, 1)], 2))
        self.assertIsNone(rows(1, [(0, 0)], 5))

    def test_binary(self):
        p = [0, 1, 0]
        self.assertIsNone(collision(p, [(0, 1)], [(1, 2)], 2))
        self.assertIsNotNone(collision(p, [(0, 1)], [(1, 2)], 3))
        self.assertIsNotNone(collision(p, [], [(1, 2)], 2))

    def test_empty(self):
        self.assertIsNone(collision([], [], [], 3))
        self.assertIsNone(collision([0, 0], [], [], 1))
        with self.assertRaises(ValueError):
            collision([0], [(-1, 0)], [], 3)
