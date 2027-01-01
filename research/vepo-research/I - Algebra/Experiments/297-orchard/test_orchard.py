import unittest

from orchard import minimum, feasible


class Star(unittest.TestCase):
    def test_simple(self):
        p = (5, 2, 1, 1)
        q = (5, 4, 1, 1)
        w = minimum(p, [q])
        self.assertEqual((w.roots, w.files), (2, 2))
        self.assertTrue(feasible(p, w))
        self.assertFalse(feasible(q, w))
        self.assertIsNone(minimum(q, [p]))
        self.assertEqual(minimum(q, []).files, 0)

    def test_reject(self):
        with self.assertRaises(ValueError):
            minimum((1, 2, 1, 1), [])
