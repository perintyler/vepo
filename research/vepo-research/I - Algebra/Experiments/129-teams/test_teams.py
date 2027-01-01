from itertools import product
import unittest

from teams import factor


def select(winners):
    return lambda scores: max(winners, key=lambda x: sum(row[t] for row, t in zip(scores, x)))


class TeamTests(unittest.TestCase):
    def test_affine(self):
        z = factor([2, 2], [(0, 1, [[0, 1], [1, 0]])], select([(0, 0), (1, 1)]))
        self.assertEqual(z.rank, 1)
        self.assertEqual(z.affine, ((0, 1),))

    def test_interaction(self):
        z = factor([2, 2], [(0, 1, [[0, 0], [1, 0]])],
                   select([(0, 0), (0, 1), (1, 1)]))
        self.assertEqual(z.affine, ((0,), (1,)))
        self.assertEqual(z.blocks, ((0, 1),))

    def test_cancellation(self):
        w = [(x, x, y) for x, y in product(range(2), repeat=2)]
        z = factor([2]*3, [(0, 1, [[0, 2], [2, 0]]),
                           (0, 2, [[0, 0], [0, 1]]),
                           (1, 2, [[0, 0], [0, -1]])], select(w))
        self.assertEqual(z.blocks, ((0, 1), (2,)))
        self.assertLessEqual(z.calls, 2*z.rank+3)

    def test_trivial(self):
        self.assertEqual(factor([], [], select([()])).blocks, ())
        self.assertEqual(factor([2, 2], [], select([(1, 0)])).blocks, ((0,), (1,)))
        with self.assertRaises(ValueError):
            factor([2], [], lambda _: (2,))
