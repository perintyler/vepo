"""Adversarial declared-footprint game."""

import unittest

from footprints import Footprints


class ImpactTests(unittest.TestCase):
    def test_challenge(self):
        h = Footprints([0]*4, [[0, 1], [1, 2], [2, 3]], 2)
        self.assertFalse(h.viable([0, 2], [1, 3]))
        self.assertTrue(h.viable([0, 2], [1]))
        self.assertEqual(h.repair([0, 2], [1, 3]), (3,))

    def test_immune(self):
        h = Footprints([0, 1, 1], [[1, 2]], 2)
        self.assertTrue(h.viable([0], [1, 2]))
        self.assertEqual(h.repair([1], [0, 2]), (0, 2))

    def test_declared(self):
        h = Footprints([0]*4, [[0, 1], [2, 3]], 2, memoize=False)
        self.assertTrue(h.viable([0, 2], [1, 3]))
        self.assertIsNone(h.repair([], [0, 1, 2], 2))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Footprints([1, 2], [[1, 0]], 1)
        h = Footprints([1], [], 0)
        with self.assertRaises(ValueError):
            h.repair([0], [0])
        with self.assertRaises(IndexError):
            h.viable([1], [])
