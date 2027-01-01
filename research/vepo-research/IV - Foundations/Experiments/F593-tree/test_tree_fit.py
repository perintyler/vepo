from fractions import Fraction
from itertools import combinations_with_replacement, product
import unittest

from team_inspection import inspect
from tree_fit import fit


class TreeFitTest(unittest.TestCase):
    def test_oracle(self):
        self.assertLessEqual(2 * (6*136*4*112 + 3*36*3*48 + 20000), 1500000)
        for m in range(1, 5):
            for tail in product(*(range(i) for i in range(1, m))):
                parent = (0,) + tail
                for rows in combinations_with_replacement(range(1 << m), 2):
                    def cost(s):
                        return (Fraction(s.bit_count(), m)
                                + Fraction(5 * sum((s & r) == 0 for r in rows), 2))
                    oracle = min(map(cost, range(1 << m)))
                    connected = all(sum(1 for i, p in enumerate(parent) if
                                        r >> i & 1 and (not i or not r >> p & 1)) <= 1
                                    for r in rows)
                    for cap in range(1, m+1):
                        a = fit(parent, rows, cap=cap, max_work=80)
                        self.assertEqual(a.cost, cost(sum(1 << i for i in a.early)))
                        self.assertLessEqual(a.lower, oracle)
                        self.assertLessEqual(oracle, a.cost)
                        if connected:
                            self.assertLessEqual(a.regret_bound, Fraction(len(a.cut), m))
                        if cap == m:
                            self.assertEqual(a.regret_bound, 0)

    def test_packing(self):
        a = fit((0, 0, 0, 0, 0), (6, 24, 24), cap=1, max_work=20)
        self.assertEqual((a.lower, a.crossing, a.cut), (Fraction(2, 5), 3, (0,)))
        self.assertEqual(a.cost, 1)
        b = fit((0, 0, 0), (6,), cap=3, max_work=32)
        self.assertEqual((b.early, b.work), ((1,), 32))

    def test_inspection(self):
        rows = (0, 0, 3, 12, 9, 9)
        a = fit((0, 0, 1, 2), rows, cap=2, max_work=32)
        reads = 0
        for r in rows:
            def probe(batch):
                return tuple((s == "B" and i == 0)
                             or (s == "A" and i == 4 and bool(r >> h & 1))
                             for h, s, i in batch)
            receipt = inspect(4, a.early, probe, budget=44)
            self.assertEqual(receipt.witness is None, not r)
            reads += receipt.reads
        self.assertEqual(Fraction(reads, 4 * len(rows)), 5 + a.cost)

    def test_guards(self):
        for parent, rows, cap, work in (
            ((0,), (), 1, 4), ((), (0,), 1, 4), ((1,), (0,), 1, 4),
            ((0, 1), (1,), 1, 8), ((0,), (True,), 1, 4), ((0,), (2,), 1, 4),
            ((0,), (-1,), 1, 4), ((0,), (0,), False, 4), ((0,), (0,), 1, 0),
            ((0, 0), (0,), 2, 11), ((0,)*10000, (0,), 10000, 10000),
        ):
            with self.assertRaises(ValueError):
                fit(parent, rows, cap=cap, max_work=work)
