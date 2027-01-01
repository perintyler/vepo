import unittest

from single import Single


class SingleTests(unittest.TestCase):
    def test_collective(self):
        g = Single([0]*8, [(0, 3, 4), (0, 3, 5), (1, 5, 4), (1, 5, 3), (2, 4, 6)], 3)
        self.assertIn(7, g.locations([0, 1, 2]))
        self.assertEqual(g.leave([0, 1, 2], 7, (2, 4, 6)), 4)

    def test_product(self):
        edges = [(0, 1), (2, 3), (2, 4)]
        g = Single([0, 1, 1, 1, 1, 0], edges, 2)
        self.assertNotIn(5, g.locations([0]) | g.locations([3, 4]))
        self.assertIn(5, g.locations([0, 3, 4]))
        self.assertEqual(g.leave([0, 3, 4], 5, (0, 1)), 1)

    def test_chain(self):
        n = 8
        g = Single([0]*(2*n+2), [(i, n+i, n+i+1) for i in range(n)], 3)
        self.assertEqual(len(g.locations(range(n))), n+2)
        self.assertEqual(g.work['states'], 36)

    def test_empty(self):
        g = Single([1, 0, 1], [(), (1,)], 2)
        self.assertEqual(g.locations([0]), {2})
        self.assertEqual(g.locations([]), set())
        self.assertIsNone(g.leave([0], 2, (1,)))
        with self.assertRaises(ValueError):
            g.leave([0], 1, ())
        with self.assertRaises(IndexError):
            g.locations([-1])
