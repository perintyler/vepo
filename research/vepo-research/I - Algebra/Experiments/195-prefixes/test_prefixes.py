import unittest

from prefixes import Prefixes, improve, optimize


class PrefixTests(unittest.TestCase):
    def test_rounding_reversal(self):
        d = (1, 3, 7, 15, 31, 32)
        before = Prefixes(d, (), (31, 32))
        after = Prefixes(d, (0,), (30, 32))
        self.assertEqual((before.volume, after.volume), (16, 18))
        self.assertEqual((before.width, after.width), (4, 5))
        self.assertRaises(ValueError, after.public, 31)

    def test_empty(self):
        codec = Prefixes((), (), (0, 0))
        self.assertEqual(codec.width, 0)
        self.assertEqual(codec.merge(0, 0), 0)

    def test_budget(self):
        self.assertRaises(OverflowError, optimize, (1,), (0,), (0, 0), 2, 0)
        self.assertRaises(OverflowError, improve, (1,), (), (0, 1), 2, 0)
        self.assertRaises(ValueError, optimize, (1,), (), (0, 1), 1)
