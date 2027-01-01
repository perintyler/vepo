from unittest import TestCase

from stuck import solve


class StuckTest(TestCase):
    def test_ring(self):
        d = [1, 2, 4, 11, 22, 37]
        z = solve(d, [0]*3+[1]*3, range(6))
        self.assertEqual((z.price, z.graph_bound, z.splits), (2, 1, 1))

    def test_independent(self):
        self.assertEqual(solve([1, 2], [0, 1], range(2)).price, 0)

    def test_budget(self):
        self.assertRaises(OverflowError, solve, [1, 2], [0, 1], range(2), 0)
