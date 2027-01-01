import unittest

from makespan import optimize


class Makespan(unittest.TestCase):
    def test_gap(self):
        arcs = [(i, j) for i in range(3) for j in range(3, 6)]
        z = optimize(6, arcs, range(6), 3)
        self.assertEqual((z.lower, z.tags), (10, 12))
        with self.assertRaises(OverflowError):
            optimize(6, arcs, range(6), 3, budget=1)

    def test_hidden(self):
        z = optimize(5, [(0, 1), (1, 2)], [0, 2, 3, 4], 3)
        self.assertEqual(z.tags, 6)
        self.assertEqual(z.levels[:3], (0, 1, 2))
        self.assertFalse(any(1 in e for e in z.barriers))

    def test_validation(self):
        self.assertEqual(optimize(0, [], [], 1).tags, 1)
        self.assertEqual(optimize(4, [], [], 99).tags, 1)
        self.assertEqual(optimize(4, [], range(4), 1).tags, 16)
        for edges, marked in [([(0, 1)], []), ([(1, 0)], []), ([], [2])]:
            with self.assertRaises(ValueError):
                optimize(2, edges, marked, 1)
