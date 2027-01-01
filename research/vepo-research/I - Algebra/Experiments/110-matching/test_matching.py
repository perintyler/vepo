import unittest
from matching import Forest, Packing


class MatchingTests(unittest.TestCase):
    def test_star(self):
        g = Forest([0]*5, [(0, 1)], [(0, i) for i in range(2, 5)])
        self.assertEqual(g.needed(), 0)
        self.assertFalse(g.step(1, lambda a, b: False))
        self.assertLessEqual(g.work['queries'], 2)

    def test_cycle(self):
        with self.assertRaises(ValueError):
            Forest([0]*3, [], [(0, 1), (1, 2), (2, 0)]).needed()

    def test_double(self):
        g = Packing([0, 0, 0])
        self.assertFalse(g.repair(lambda a, b: False))
        self.assertEqual(g.work['queries'], 1)
        self.assertTrue(g.step(0, lambda a, b: True))
        self.assertEqual(g.work['queries'], 3)

    def test_expiry(self):
        g = Packing([0, 0, 1, 1])
        self.assertFalse(g.repair(lambda a, b: False))
        self.assertTrue(g.step(0, lambda a, b: True))

    def test_guards(self):
        self.assertTrue(Packing([]).repair(None))
        g = Packing([0, 0])
        with self.assertRaises(ValueError):
            g.step(0, None)
        with self.assertRaises(ValueError):
            g.repair(lambda i, j: 0)
