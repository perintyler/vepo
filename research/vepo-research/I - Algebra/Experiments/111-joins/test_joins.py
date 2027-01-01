import unittest

from joins import Universe, Ranked


class RankTests(unittest.TestCase):
    def test_pair(self):
        u = Universe(4)
        g = Ranked(u, [(0, 0, 1, 2), (0,)*4])
        b = u.facts(different=[(1, 2), (1, 3)])
        self.assertEqual([u.lower(b, p) for p in g.levels], [1, 1])
        self.assertEqual(g.cost[b], 2)

    def test_false_safety(self):
        u = Universe(5)
        g = Ranked(u, [(0, 0, 0, 1, 2), (0,)*5])
        b = u.facts(different=[(0, 1), (2, 3)])
        self.assertEqual([u.lower(b, p) for p in g.levels], [0, 0])
        self.assertEqual(g.cost[b], 1)
        self.assertEqual(g.cost[u.reset[b][0]], 3)

    def test_cross_facts(self):
        u = Universe(5)
        g = Ranked(u, [(0, 0, 0, 1, 1)])
        b = u.facts([(1, 3)], [(2, 4)])
        self.assertEqual(u.lower(b, g.levels[0]), 1)
        self.assertEqual(g.cost[b], 2)

    def test_unsupported(self):
        u = Universe(3)
        with self.assertRaises(ValueError):
            Ranked(u, [(0, 0, 1), (1, 0, 0)])
        with self.assertRaises(ValueError):
            u.facts([(0, 1)], [(1, 0)])
