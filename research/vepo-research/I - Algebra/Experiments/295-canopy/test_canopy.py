import unittest

from canopy import combined
from pooled import project


class Tries(unittest.TestCase):
    def test_distinguish(self):
        x = [b'a/x', b'a/y']
        y = [b'a/b/c/d']
        z = [b'p/q/r']
        self.assertEqual(project(combined(x, 3)), project(combined(y, 3)))
        self.assertEqual(project(combined(x+z, 3)), ((6, 3), (7, 2)))
        self.assertEqual(project(combined(y+z, 3)), ((6, 4), (7, 2)))

    def test_general(self):
        self.assertEqual(combined([], 4), ((0, 0, 0, 0, 0),))
        with self.assertRaises(ValueError):
            combined([b'a', b'a/c'], 3)
        with self.assertRaises(ValueError):
            combined([], 0)
