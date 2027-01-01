from fractions import Fraction
from unittest import TestCase

from round_optimum import optimum
from round_plan import schedule


def path_counts(n):
    return ((1, n),) + tuple(((1 << i) | (1 << j), 1)
                             for i in range(n) for j in range(i + 2, n))


class OptimumTests(TestCase):
    def test_repair_gap(self):
        counts = path_counts(5)
        approx = schedule(5, counts, workers=2, limit=2)
        result = optimum(5, counts, workers=2, limit=2)
        self.assertEqual(result.risk, Fraction(1, 11))
        self.assertEqual(approx.risk - result.risk, Fraction(2, 11))
        self.assertEqual(result.original_rounds, 4)
        self.assertEqual(result.optimal_sequential_risk, 0)
        self.assertEqual(tuple(map(len, result.batches)), (2, 2))

    def test_same_cost_when_unrestricted(self):
        counts = path_counts(7)
        for workers, limit in ((1, 6), (3, 6), (6, 1)):
            self.assertEqual(optimum(7, counts, workers=workers, limit=limit),
                             schedule(7, counts, workers=workers, limit=limit))

    def test_duplicated_rows_and_ties(self):
        counts = path_counts(6)
        a = optimum(6, counts, workers=3, limit=2)
        b = optimum(6, counts + counts[::-1], workers=3, limit=2)
        self.assertEqual(a, b)
        self.assertEqual(sorted(i for batch in a.batches for i in batch),
                         sorted(i for i, p in enumerate(a.parent) if p is not None))

    def test_boundaries(self):
        self.assertEqual(optimum(2, ((3, 4),), workers=1, limit=1).risk, 1)
        p = optimum(12, path_counts(12), workers=6, limit=2)
        self.assertEqual(len(p.batches), 2)
        for n in (0, True, 13):
            with self.assertRaises(ValueError):
                optimum(n, ((0, 1),), workers=10, limit=2)
        with self.assertRaises(ValueError):
            optimum(5, ((0, 1),), workers=1, limit=2)
