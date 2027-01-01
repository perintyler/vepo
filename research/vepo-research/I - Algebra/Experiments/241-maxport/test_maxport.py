import unittest

from maxport import two, decide


class Two(unittest.TestCase):
    def test_matching(self):
        d = (1, 2, 4, 9, 18, 36)
        self.assertIsNone(two(d, 7, 3).jumps)
        self.assertIsNotNone(two(d, 7, 4).jumps)
        self.assertFalse(two(d, 7, 4, limit=1).exact)

    def test_no_edges(self):
        self.assertEqual(two([], 0, 0).jumps, ())
        self.assertIsNone(two([1, 3], 3, 1).jumps)

    def test_local_tails(self):
        d = (1, 3, 7, 8, 16, 39, 72, 144)
        self.assertIsNotNone(two(d, 31, 4).jumps)

    def test_longer(self):
        d = (1, 3, 7, 15, 17, 51, 119, 255)
        self.assertIsNone(decide(d, 15, 8, 3).jumps)
        self.assertEqual(decide(d, 15, 8, 4).jumps, ())
        self.assertFalse(decide(d, 15, 8, 3, scans=0).exact)
