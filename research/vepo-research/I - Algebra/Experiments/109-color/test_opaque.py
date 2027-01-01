import unittest

from opaque import Colors


class ColorTests(unittest.TestCase):
    def test_pivot(self):
        g = Colors([0]*4, [(0, 1)], [(1, 2)])
        self.assertFalse(g.repair(None))
        self.assertFalse(g.step(1, lambda a, b: False))
        self.assertLessEqual(g.work['queries'], 2)

    def test_same_color(self):
        g = Colors([0]*5)
        self.assertEqual(g.needed(), 4)
        self.assertTrue(g.repair(lambda a, b: True))
        self.assertEqual(g.work['queries'], 4)
        self.assertTrue(g.step(0, lambda a, b: True))
        self.assertEqual(g.work['queries'], 5)

    def test_separate(self):
        groups = [0, 0, 1, 1]
        a = Colors(groups, [], [(0, 1)])
        self.assertEqual(a.needed(), 0)
        self.assertFalse(a.repair(None))
        self.assertTrue(a.step(0, lambda i, j: True))
        self.assertEqual(a.work['queries'], 2)

    def test_cycle(self):
        g = Colors([0]*5, [], [(i, (i+1)%5) for i in range(5)])
        self.assertEqual(g._solve()[0], -2)

    def test_guards(self):
        with self.assertRaises(ValueError):
            Colors([0, 1], [(0, 1)])
        with self.assertRaises(ValueError):
            Colors([0, 0], [(0, 1)], [(0, 1)])
        self.assertTrue(Colors([]).repair(None))
