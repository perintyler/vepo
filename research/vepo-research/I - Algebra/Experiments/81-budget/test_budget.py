"""Capped flat encodings, read allocation and unsupported frontier points."""

import unittest

from budget import fit_blob
from ribbon import encode, render


class BudgetTests(unittest.TestCase):
    def test_limits(self):
        p = [(1, b'x', b'y'), (2, b't', b't')]
        self.assertIsNone(fit_blob(p, 0))
        q = fit_blob(p, 1, max_matches=0, max_points=0)
        self.assertEqual(q.frontier, ((1, 27),))
        self.assertEqual(render(q.blob, (1,)), b'yt')
        self.assertEqual(fit_blob([], 0).frontier, ((0, 8),))
        with self.assertRaises(ValueError):
            fit_blob(p + p, 5)
        with self.assertRaises(ValueError):
            fit_blob(p, -1)

    def test_guard(self):
        p = [(2, b'x' + b'a' * 50 + b'x', b'y' + b'a' * 50 + b'y')]
        with self.assertRaises(OverflowError):
            fit_blob(p, 2, max_matches=10)
        with self.assertRaises(OverflowError):
            fit_blob(p, 2, max_points=10)

    def test_tradeoff(self):
        a, b, c, d = (t * n for t, n in zip((b'a', b'b', b'c', b'd'), (19, 18, 18, 18)))
        p = [(0, b'x' + b'x'.join((a, b, c, d)) + b'x',
              b'y' + b'y'.join((b, c, d, a)) + b'y')]
        q = fit_blob(p, 4)
        self.assertEqual(q.frontier, ((1, 180), (2, 177), (3, 176), (4, 174)))
        self.assertEqual(fit_blob(p, 3).frontier, q.frontier[:-1])

    def test_allocate(self):
        p = [(i, b'x' + b'z' * n + b'x', b'y' + b'z' * n + b'y')
             for i, n in enumerate((19, 22, 20))]
        q = fit_blob(p, 5)
        raw = encode(p)
        self.assertEqual(q.reads, 5)
        self.assertEqual(len(raw) - len(q.blob), 10)
        for m in range(8):
            on = {i for i in range(3) if m >> i & 1}
            self.assertEqual(render(q.blob, on), render(raw, on))

    def test_tie(self):
        p = [(0, b'0' + b'x' * 16 + b'0', b'1' + b'x' * 16 + b'1')]
        self.assertEqual(fit_blob(p, 20).reads, 1)
