import unittest
from frontiers import solve


class FrontierTests(unittest.TestCase):
    def test_scalar_gap(self):
        star = [14, 1, 1, 1]
        self.assertEqual(sum(solve(star, total=True).costs), 6)
        self.assertIsNone(solve(star, cap=3))
        self.assertEqual(max(solve(star).costs), 4)

    def test_order(self):
        g = [6, 5, 3, 0]
        self.assertEqual(max(solve(g, range(4)).costs),
                         max(solve(g, reversed(range(4))).costs))
        self.assertEqual(solve([]).costs, (1, 1))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            solve([1])
        with self.assertRaises(OverflowError):
            solve([0], budget=1)
