from fractions import Fraction
from unittest import TestCase

from round_plan import schedule


def path_counts(n):
    return ((1, n),) + tuple(((1 << i) | (1 << j), 1)
                             for i in range(n) for j in range(i + 2, n))


class RoundPlanTests(TestCase):
    def check_batches(self, p, workers, limit):
        times = {}
        for t, batch in enumerate(p.batches):
            self.assertTrue(1 <= len(batch) <= workers)
            for i in batch:
                self.assertNotIn(i, times)
                times[i] = t
        self.assertEqual(len(times), len(p.parent) - 1)
        root = p.parent.index(None)
        self.assertNotIn(root, times)
        times[root] = len(p.batches)
        for i, v in enumerate(p.parent):
            if v is not None:
                self.assertLess(times[i], times[v])
        self.assertLessEqual(len(p.batches), limit)
        self.assertEqual(max(j + (c + workers - 1) // workers
                             for j, c in enumerate(p.depth_counts)), len(p.batches))

    def test_uncompressed_path(self):
        for workers in (1, 2, 8):
            p = schedule(8, path_counts(8), workers=workers, limit=7)
            self.check_batches(p, workers, 7)
            self.assertEqual((p.risk, p.original_rounds), (0, 7))
            self.assertEqual(p.depth_counts, tuple(range(7, 0, -1)))

    def test_deadlines(self):
        for n, workers, limit in ((8, 7, 1), (11, 5, 2), (18, 3, 6),
                                  (21, 10, 9), (32, 4, 14)):
            p = schedule(n, path_counts(n), workers=workers, limit=limit)
            self.check_batches(p, workers, limit)
            self.assertEqual(p.original_rounds, n - 1)
            self.assertEqual(p.optimal_sequential_risk, 0)
            self.assertGreater(p.risk, 0)

    def test_single_batch_may_change_root(self):
        rows = ((1, 1), (3, 4), (5, 9))
        p = schedule(3, rows, workers=2, limit=1)
        self.assertEqual(p.risk, Fraction(5, 14))
        self.assertEqual(p.parent.index(None), 1)
        self.check_batches(p, 2, 1)

    def test_large_sparse(self):
        rows = ((0, 5), (1, 7), (3, 1), (3, 2))
        p = schedule(4096, rows, workers=128, limit=32)
        self.check_batches(p, 128, 32)

    def test_invalid(self):
        for workers, limit in ((1, 2), (0, 5), (True, 4), (4097, 1),
                               (3, False), (3, 4097), (3, 0)):
            with self.assertRaises(ValueError):
                schedule(4, ((1, 1),), workers=workers, limit=limit)
        with self.assertRaises(ValueError):
            schedule(4, ((16, 1),), workers=3, limit=1)
