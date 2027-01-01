import unittest

from propagation import Checker, events, optimize


class Propagation(unittest.TestCase):
    def test_reject(self):
        z = Checker((1, 3, 7), ((0, 1), 2))
        self.assertFalse(z.toggle(1)[0])
        self.assertEqual(z.selected, 0)
        self.assertTrue(z.toggle(0)[0])
        self.assertTrue(z.toggle(1)[0])
        self.assertFalse(z.toggle(0)[0])
        self.assertEqual(z.selected, 3)

    def test_coincident(self):
        count = events((1, 3, 7), range(3))
        self.assertEqual(count(2), 1)
        self.assertEqual(count(7), 0)
        self.assertRaises(ValueError, events, (1, 3), (1, 0))

    def test_idle(self):
        count = events((1, 2, 4), range(3))
        cost, t, _ = optimize(range(3), 2, count)
        self.assertEqual(cost, 0)
        self.assertEqual(Checker((1, 2, 4), t).toggle(0), (True, 0))
