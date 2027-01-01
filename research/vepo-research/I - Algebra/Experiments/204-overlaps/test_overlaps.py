import unittest

from overlaps import Notice, color, profiles


class Overlap(unittest.TestCase):
    def test_middle(self):
        h = Notice((1, 3, 7), 5)
        self.assertEqual(len(h.labels), 3)
        self.assertEqual(len(h.groups), 2)
        self.assertEqual(h.encode(0), h.encode(5))
        self.assertFalse(h.permits(h.encode(0), 0, 2))
        self.assertFalse(h.permits(h.encode(5), 2, 0))
        self.assertTrue(h.permits(h.encode(1), 2, 0))

    def test_odd_cycle(self):
        edges = [(1 << ((i+1) % 5)) | (1 << ((i-1) % 5)) for i in range(5)]
        c, n = color(edges)
        self.assertEqual(max(c), 2)
        self.assertGreater(n, 0)

    def test_guard(self):
        self.assertRaises(OverflowError, profiles, (1,), 1, 0)
        self.assertRaises(ValueError, profiles, (1,), 2)
