from fractions import Fraction
from unittest import TestCase

from pair_gate import optimize


class PairGateTests(TestCase):
    def test_adaptive_advantage(self):
        # Zero edges form a path, and every star uses a positive edge.
        result = optimize(4, ((5, 1), (9, 1), (10, 1), (4, 3)))
        self.assertEqual(result.order[-1], 2)
        self.assertEqual(result.risk, 0)
        self.assertEqual(result.fixed_index, 2)
        self.assertEqual(result.fixed_risk, Fraction(1, 6))

    def test_zero_components_and_duplicate_counts(self):
        # Zero edges 01 and 23, with four observed edges between components.
        rows = ((5, 1), (5, 5), (6, 2), (9, 4), (10, 3), (0, 2), (15, 3))
        self.assertEqual(optimize(4, rows).risk, Fraction(2, 20))
        self.assertEqual(optimize(4, rows), optimize(4, rows[::-1]))

    def test_dense(self):
        result = optimize(3, ((3, 8), (5, 3), (6, 1), (1, 4), (2, 2)))
        self.assertEqual(result.risk, Fraction(6, 18))
        self.assertEqual(result.order[-1], 0)
        self.assertEqual(result.parent, (None, 2, 0))

    def test_two_inputs(self):
        result = optimize(2, ((1, 1), (2, 7), (3, 2)))
        self.assertEqual(result.risk, Fraction(3, 10))
        self.assertEqual(result.risk, result.fixed_risk)
        self.assertEqual(result.order, (0, 1))

    def test_empty_positive_graph(self):
        result = optimize(4096, ((0, 1), ((1 << 4096) - 1, 2)))
        self.assertEqual(result.risk, 0)
        self.assertEqual(sorted(result.order), list(range(4096)))
        self.assertIsNone(result.parent[result.order[-1]])

    def test_validation(self):
        for width in (1, 4097, True, 2.0):
            with self.assertRaises(ValueError):
                optimize(width, ((0, 1),))
        for rows in ((), [], ((0, 1),) * 65537, (0,), ((1,),), ([1, 2],),
                     ((8, 1),), ((-1, 2),), ((True, 1),), ((3, False),),
                     ((3, -1),), ((3, 0),), ((1, 2**63),)):
            with self.assertRaises(ValueError):
                optimize(3, rows)
