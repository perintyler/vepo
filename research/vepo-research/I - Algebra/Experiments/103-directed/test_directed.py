import unittest

from directed import Directed


class DirectedTests(unittest.TestCase):
    def test_projection_obstruction(self):
        g = Directed([0, 0, 1, 1], [(0, 1), (0, 2), (1, 3)],
                     [False, None, True, False])
        self.assertEqual(g.needed(), 1)
        self.assertEqual(g.repair(lambda i: True), 0)
        self.assertEqual(g.step([0, 2], lambda i: True), 1)

    def test_mutual(self):
        g = Directed([0, 0, 1], [(0, 1), (2,)], [False, False, None])
        self.assertEqual(g.needed(), 1)
        g.repair(lambda i: True)
        self.assertIsNone(g.step([0, 1], lambda i: True))

    def test_masked(self):
        g = Directed([1, 0, -1], [(0, 2)], [None, False, None])
        self.assertEqual(g.needed(), 1)
        calls = []
        self.assertEqual(g.repair(lambda i: calls.append(i) or True), 0)
        self.assertEqual(calls, [2])

    def test_star(self):
        g = Directed([1, 1, 2, 0], [(0, 2), (1, 2), (3,)],
                     [False, False, True, True])
        self.assertEqual(g.deferrable(), {2})
        self.assertEqual(g.step([3], lambda i: False), 0)
        self.assertEqual(g.step([0, 2], lambda i: True), 0)

    def test_bad_leaf(self):
        g = Directed([1, 0, 0], [(0, 1), (2,)], [False, None, True])
        self.assertEqual(g.needed(), 1)
        self.assertEqual(g.repair(lambda i: False), 0)
        self.assertIsNone(g.step([0, 1], lambda i: True))

    def test_guards(self):
        self.assertIsNone(Directed([], []).repair(None))
        with self.assertRaises(ValueError):
            Directed([0]*3, [(0, 1, 2)])
        g = Directed([1, 0], [(0,)])
        with self.assertRaises(ValueError):
            g.deferrable()
        with self.assertRaises(ValueError):
            g.repair(lambda i: 1)
        g.repair(lambda i: True)
        with self.assertRaises(ValueError):
            g.step([0, 1], lambda i: False)
