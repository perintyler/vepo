import unittest
from itertools import product

from density_guard import capacity, inspect, quote


class DensityTests(unittest.TestCase):
    def check(self, a, b, d):
        n = len(a)
        seen, steps = {}, []
        limit = quote(n, d)

        def probe(batch):
            steps.append(batch)
            self.assertTrue(batch)
            for s, i in batch:
                self.assertIn(s, ("A", "B"))
                self.assertTrue(0 <= i < n)
                self.assertNotIn((s, i), seen)
                seen[s, i] = (a if s == "A" else b)[i]
            return tuple(seen[v] for v in batch)

        out = inspect(n, d, probe, budget=limit)
        self.assertEqual(out.acquired, tuple(seen))
        self.assertEqual(out.batches, len(steps))
        self.assertLessEqual(out.batches, 2)
        self.assertLessEqual(len(seen), limit)
        conflict = max((i for i in range(n) if a[i]), default=-1) >= next(
            (i for i in range(n) if b[i]), n)
        if out.cut is not None:
            self.assertFalse(conflict)
            self.assertIsNone(out.witness)
            for i in range(n):
                self.assertIs(seen["B" if i < out.cut else "A", i], False)
        elif out.witness is not None:
            i, j = out.witness
            self.assertTrue(i >= j and seen["A", i] and seen["B", j])
        else:
            self.assertTrue(out.deferred)
            self.assertLess(d, n)
            self.assertTrue(conflict or sum(not x and not y for x, y in zip(a, b)) > d)
        return out

    def test_all_small_tapes(self):
        for n in range(1, 7):
            for bits in product((False, True), repeat=2*n):
                for d in (range(n+1) if n < 6 else (0, 1, 6)):
                    self.check(bits[:n], bits[n:], d)

    def test_gaps_and_erasures(self):
        for n in (7, 8, 11, 16, 23):
            for k in range(n+1):
                for erased in range(-1, n):
                    a = tuple(i < k and i != erased for i in range(n))
                    b = tuple(i >= k and i != erased for i in range(n))
                    self.assertIsNotNone(self.check(a, b, int(erased >= 0)).cut)

    def test_untrusted(self):
        self.assertIsNotNone(self.check((False,)*8, (False,)*8, 0).cut)
        self.assertTrue(self.check((False,)*7 + (True,), (False,)*8, 0).deferred)
        self.assertEqual(self.check((False, False), (False, True), 1).cut, 1)

    def test_inverse(self):
        self.assertEqual([capacity(3, d) for d in range(4)], [15, 11, 9, 9])
        for n in (1, 2, 7, 42, 10**30):
            for d in (0, 1, 7, n):
                c = quote(n, d) - n
                self.assertLess(capacity(c-1, d), n)
                self.assertGreaterEqual(capacity(c, d), n)

    def test_reject(self):
        for n, d, budget in ((0, 0, 1), (1, True, 2), (8, 0, 9), (8, -1, 12),
                             (1, 1, True), (1, 2, 2.0)):
            with self.assertRaises(ValueError):
                inspect(n, d, self.fail, budget=budget)
        for f in (lambda row: (), lambda row: (0,)*len(row), lambda row: [False]*len(row)):
            with self.assertRaises(ValueError):
                inspect(8, 0, f, budget=10)
