import unittest

from notices import obligations, optimize


class Notices(unittest.TestCase):
    def test_cycle(self):
        # Sender sides {0,3,4}, {1,2,5}. Jobs 4,5 need {1,2}, {0,3}.
        down = (1, 2, 5, 10, 23, 43)
        a = list(obligations(down, 25).values())
        b = list(obligations(down, 38).values())
        self.assertEqual(optimize(down, a).notices, 1)
        self.assertEqual(optimize(down, b).notices, 1)
        self.assertEqual(optimize(down, a+b).notices, 3)

    def test_star(self):
        d = (1, 2, 4, 11, 21)
        self.assertEqual(optimize(d, obligations(d, 7).values()).notices, 1)

    def test_limits(self):
        self.assertRaises(ValueError, optimize, (1,), [0])
        self.assertRaises(OverflowError, optimize, (1,), [1], 1)
        self.assertEqual(optimize((1, 2), []).notices, 0)
