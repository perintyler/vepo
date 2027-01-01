import unittest
from itertools import permutations

from certify import certify
from reads import Source
from witness import Probe


def panel(n, hits):
    return tuple(tuple(Probe(Source("c" * 64, f"p{i}_{j}.py"), (i, j) in hits)
                       for j in range(n)) for i in range(n))


def clean(delta, names):
    return dict.fromkeys(names, False)


class CertifyTest(unittest.TestCase):
    def test_work(self):
        for n in range(1, 6):
            for p in permutations(range(n)):
                board = panel(n, set(enumerate(p)))
                for caps in ({}, {"total_cap": True}, {"row_caps": (0,)},
                             {"row_caps": (0,), "column_caps": (n - 1,)}):
                    r = certify(board, inspect=clean, **caps)
                    self.assertEqual(r.columns, p)
                    cells = [cell for wave in r.batches for cell in wave]
                    self.assertLessEqual(len(cells), r.limit)
                    self.assertEqual(r.sources, len(cells))
                    self.assertTrue(set(enumerate(p)) <= set(cells))

    def test_default_checks_hidden_violations(self):
        board = panel(3, {(0, 0), (1, 1), (2, 2), (0, 2)})
        r = certify(board, inspect=clean)
        self.assertIsNone(r.columns)
        self.assertEqual(r.sources, 9)
        # A false cap can hide a fourth hit.
        self.assertEqual(certify(board, inspect=clean, total_cap=True).columns, (0, 1, 2))

    def test_invalid(self):
        for caps in ({}, {"total_cap": True}, {"column_caps": (0,)}):
            for hits in (set(), {(0, 1), (1, 0)}, {(1, 2), (2, 2)}):
                self.assertIsNone(certify(panel(3, hits), inspect=clean, **caps).columns)
        r = certify(panel(4, {(2, 1), (3, 1)}), total_cap=True, inspect=clean)
        self.assertIsNone(r.columns)
        self.assertEqual(len(r.batches), 1)

    def test_confirmed_hits(self):
        r = certify(panel(9, {(i, i) for i in range(9)}), total_cap=True, inspect=clean)
        self.assertEqual(r.limit, 45)
        self.assertEqual(r.sources, 45)
        self.assertEqual(r.batches[-1], tuple((i, i) for i in range(9)))

    def test_limits(self):
        p = panel(5, {(i, i) for i in range(5)})
        self.assertEqual(certify(p, row_caps=(0,), column_caps=(2,), inspect=clean).limit, 18)
        for bad in ({"total_cap": 1}, {"row_caps": (0, 0)}, {"row_caps": (True,)},
                    {"column_caps": (-1,)}, {"row_caps": (0,), "total_cap": True}):
            with self.assertRaises(ValueError):
                certify(p, inspect=clean, **bad)
        with self.assertRaises(ValueError):
            certify(p, inspect=lambda delta, names: {})
