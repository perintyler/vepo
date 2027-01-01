import unittest
from fractions import Fraction as F
from itertools import product
from math import comb

from team_inspection import _finite_score, inspect, plan


class FiniteTests(unittest.TestCase):
    def test_scores(self):
        for k in (3, 6, 11):
            for t in range(1, min(5, k)):
                for d in range(t+1):
                    f, error = _finite_score(k, t, d)
                    for j in range(k+1):
                        mean = sum(v*comb(j, i)*comb(k-j, t-i)
                                   for i, v in enumerate(f)) / comb(k, t)
                        self.assertLessEqual(abs(mean - int(j == 0)), error)

    def test_finite_prices(self):
        for m, t in ((8, 8), (12, 8), (16, 9)):
            for j in (0, 1, 3, m):
                # Exact t-sample counts, population with j marked chains.
                hist = tuple(10**7*comb(j, i)*comb(m-j, t-i) for i in range(t+1))
                fit = plan(m, hist, degree=6, stride=2, max_work=10000)

                def price(k):
                    return F(k, m)+5*F(comb(m-j, k), comb(m, k))

                for b in fit.bands:
                    self.assertLessEqual(b.lower, price(b.early))
                    self.assertGreaterEqual(b.upper, price(b.early))
                opt = min(price(k) for k in range(m+1))
                self.assertLessEqual(price(fit.early)-opt, fit.regret)
                if t == m and j == 1:
                    self.assertEqual(fit.early, m)

    def test_all_single_tapes(self):
        for a, b in product(range(256), repeat=2):
            def probe(row):
                return tuple(bool((a if s == "A" else b) >> i & 1) for h, s, i in row)
            out = inspect(1, (0,) if (a^b) & 1 else (), probe, budget=11)
            self.assertLessEqual(out.reads, 11)
            if b and a >= b & -b:
                h, i, j = out.witness
                self.assertTrue(h == 0 and i >= j and a >> i & 1 and b >> j & 1)
            else:
                cut, = out.cuts
                self.assertFalse(a >> cut or b & ((1 << cut)-1))

    def test_team(self):
        for bits in product((False, True), repeat=5):
            for early in ((), (0, 3), (1, 4, 3, 2, 0)):
                seen = {}

                def probe(batch):
                    for h, s, i in batch:
                        self.assertNotIn((h, s, i), seen)
                        seen[h, s, i] = i == 0 if s == "B" else bits[h] and i == 4
                    return tuple(seen[p] for p in batch)

                out = inspect(5, early, probe, budget=55)
                stopped = any(bits[h] for h in early)
                self.assertEqual(out.batches, 1 if stopped else 2)
                self.assertEqual(out.reads, len(seen))
                self.assertEqual(out.reads, 25+len(early)+(0 if stopped else 25))
                if any(bits):
                    h, i, j = out.witness
                    self.assertTrue(i >= j and seen[h, "A", i] and seen[h, "B", j])
                else:
                    for h, cut in enumerate(out.cuts):
                        for i in range(8):
                            self.assertIs(seen[h, "B" if i < cut else "A", i], False)

    def test_invalid(self):
        for ids, budget in (((0, 0), 22), ((True,), 22), ((2,), 22), ((), 21)):
            with self.assertRaises(ValueError):
                inspect(2, ids, self.fail, budget=budget)
        for answer in (lambda b: (), lambda b: (0,)*len(b)):
            with self.assertRaises(ValueError):
                inspect(2, (), answer, budget=22)
        for m, hist, d, limit in ((2, (1, 1, 1, 1), 2, 1000), (1, (0, 0), 1, 1000),
                                  (2, (1, 0), 2, 1000), (1000, (1, 2), 1, 2)):
            with self.assertRaises(ValueError):
                plan(m, hist, degree=d, max_work=limit)
