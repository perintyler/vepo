from fractions import Fraction as F
from itertools import combinations_with_replacement
import unittest

from worker_capacity import worker_capacity


class WorkerCapacityTests(unittest.TestCase):
    def test_pause(self):
        plan = worker_capacity((3, 1, 6), 2)
        self.assertEqual(plan.order, (2, 0, 1))
        self.assertEqual(plan.peak, F(10, 13))
        self.assertEqual(plan.prices, (F(8, 13), F(5, 13)))
        self.assertEqual(set(plan.mixture), {(F(10, 13), (1, 1)), (F(3, 13), (0, 2))})

    def test_frontiers(self):
        for m, expected in [(3, F(6, 7)), (4, F(5, 4)), (6, 2), (7, F(12, 5))]:
            self.assertEqual(worker_capacity((1,) * m, 2).peak, expected)
        self.assertEqual(worker_capacity((3, 5, 1, 7), 1).peak, 3)
        self.assertEqual(worker_capacity((8, 1), 7).peak, F(1, 7))
        self.assertEqual(worker_capacity((1, 1, 1), 3).peak, F(5, 9))

    def test_scale(self):
        self.assertEqual(worker_capacity((8, 2, 3, 9), 4),
                         worker_capacity((80, 20, 30, 90), 4))

    def test_certificates(self):
        for m in range(2, 7):
            weights = tuple(2**i for i in reversed(range(m)))
            for r in range(1, 6):
                p = worker_capacity(weights, r)
                self.assertEqual(sum(p.prices), 1)
                self.assertGreaterEqual(min(p.prices), 0)
                self.assertEqual(sum(w for w, _ in p.mixture), 1)
                self.assertTrue(all(w > 0 for w, _ in p.mixture))
                self.assertLessEqual(len(p.mixture), r)
                loads = {}
                for cuts in combinations_with_replacement(range(m), r - 1):
                    path = tuple(b - a for a, b in zip((0, *cuts), (*cuts, m - 1)))
                    v = [F(n * sum(weights[i:]), sum(weights))
                         for i, n in zip((0, *cuts), path)]
                    loads[path] = v
                    self.assertGreaterEqual(sum(a * b for a, b in zip(p.prices, v)), p.peak)
                self.assertEqual(max(sum(w * loads[path][j] for w, path in p.mixture)
                                     for j in range(r)), p.peak)

    def test_invalid(self):
        for w in [[], (), (1,), (1, 0), (True, 1), (2.0, 1), (2, -1)]:
            with self.assertRaises(ValueError):
                worker_capacity(w, 2)
        for bad in [True, 1.0, 0, -1]:
            with self.assertRaises(ValueError):
                worker_capacity((1, 1), bad)
            with self.assertRaises(ValueError):
                worker_capacity((1, 1), 1, pivot_limit=bad)
        with self.assertRaises(RuntimeError):
            worker_capacity((1, 1), 2, pivot_limit=1)
