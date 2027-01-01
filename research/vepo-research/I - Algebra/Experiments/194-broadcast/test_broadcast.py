import unittest

from broadcast import Broadcast, compact, longest, split


class Shared(unittest.TestCase):
    def test_line(self):
        down = [1, 3, 7, 15, 31, 63]
        chain = longest(down)
        a, m, _ = compact(down, chain, (0, 0), 2)
        self.assertEqual(len(a), 2)
        codec = Broadcast(down, a, m, 2)
        for i in range(7):
            for j in range(7):
                x, y = (1 << i)-1, (1 << j)-1
                self.assertEqual(codec.merge(codec.encode(x), codec.encode(y)),
                                 codec.encode(x | y))

    def test_strict(self):
        # OR of the two upper vertices beats every public bit projection.
        ideals = [0, 1, 2, 3, 7, 11, 15]
        self.assertEqual(sum(bool(x & 12) for x in ideals), 3)
        for i in range(4):
            self.assertIn(sum((x >> i) & 1 for x in ideals), (2, 5))

    def test_reject(self):
        down = [1, 2, 4]
        self.assertIsNone(split(down, (), 2)[0])
        self.assertRaises(OverflowError, split, down, (), 2, 0)
        self.assertRaises(ValueError, Broadcast, down, (0, 1), (4, 0))
        self.assertRaises(ValueError, Broadcast, down, (0,), (0, 2))
        self.assertRaises(ValueError, Broadcast, down, (), (7, 0), 2)
