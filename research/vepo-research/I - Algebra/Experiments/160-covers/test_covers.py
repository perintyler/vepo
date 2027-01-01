import unittest
from covers import Network, partition
from realize import realize


class Covers(unittest.TestCase):
    def test_cycle(self):
        g = Network(3, [(0, 1), (1, 2), (2, 0)])
        paths = partition(g.n, g.arcs)
        self.assertEqual(len(paths), 1)
        word = g.realize(paths)
        self.assertEqual(len(word), 10)
        self.assertEqual(g.extract(word), paths)
        self.assertEqual(len(g.extract(realize(g.plan))), 3)

    def test_fork(self):
        g = Network(4, [(0, 1), (0, 2), (0, 3)])
        self.assertEqual(len(partition(g.n, g.arcs)), 3)
        with self.assertRaises(ValueError):
            g.extract(())
