"""Exhaustive affine comparisons, nonmonotone optima and codec checks."""

from fractions import Fraction
from random import Random
import unittest

from affine_sweep import bits, sweep
from donor_response import decode, encode
from order_blocks import Work


class SweepTests(unittest.TestCase):
    def test_intervals(self):
        rng = Random(552)
        for _ in range(400):
            n = rng.randint(1, 8)
            cost = [(rng.randint(-30, 10), rng.randint(1, 20)) for _ in range(n)]
            forbidden = []
            for i in range(rng.randrange(15)):
                scope = rng.randint(1, (1 << n)-1)
                value = rng.randint(1, (1 << n)-1) & scope
                if value:
                    forbidden.append((scope, value))

            def oracle(z):
                for s, m in forbidden:
                    if z & s == m:
                        return frozenset(bits(s))
                return {}

            curve, _ = sweep(cost, oracle, Work())
            lines = [(sum(cost[i][0] for i in bits(z)), sum(cost[i][1] for i in bits(z)), z)
                     for z in range(1 << n) if oracle(z) == {}]
            for k, (t, a, b, z, m) in enumerate(curve):
                self.assertIn((a, b, z), lines)
                end = curve[k+1][0] if k+1 < len(curve) else t+2
                sample = (t+end)/2
                for u, v, y in lines:
                    if u+v*sample == a+b*sample:
                        self.assertFalse((z ^ y) & ~m)
                for h in [t, end]:
                    self.assertEqual(a+h*b, min(x+h*y for x, y, _ in lines))
            self.assertEqual(curve[-1][2], 0)
            data = encode([z for _, _, _, z, _ in curve])
            self.assertEqual(decode(data, cost, 0, 1), [r[:4] for r in curve])

    def test_reversal(self):
        family = ["0000", "1000", "0110", "1101", "1111"]
        weights = [1, 3, 1, 10]
        cost = [(w*(5-2*sum(int(x[j]) for x in family)), w) for j, w in enumerate(weights)]
        masks = {int(x[::-1], 2) for x in family}
        curve, _ = sweep(cost, lambda z: {} if z in masks else frozenset(range(4)), Work())
        self.assertEqual([r[3] for r in curve], [6, 1, 0])
        self.assertEqual(curve[1][0], Fraction(1, 3))
        for t, chosen in [(Fraction(0), 6), (Fraction(1, 10), 1)]:
            vals = {z: sum(cost[i][0]+5*t*cost[i][1] for i in bits(z)) for z in masks}
            self.assertLess(vals[chosen], min(v for z, v in vals.items() if z != chosen))

    def test_ties(self):
        curve, _ = sweep([(-1, 1), (-1, 1)], lambda z: frozenset([0, 1]) if z == 3 else {}, Work())
        self.assertEqual(curve[0][4], 3)
        self.assertEqual(curve[-1][4], 0)
        self.assertEqual(curve[-1][0], 1)
        curve, _ = sweep([(0, 1)], lambda z: {}, Work())
        self.assertEqual(curve, [(0, 0, 0, 0, 0)])

    def test_close_breakpoints(self):
        n = 10**40
        cost = [(-n, 1), (-n-1, 1)]
        lines = decode(encode([3, 2, 0]), cost, 2*n+1, n)
        self.assertLess(lines[1][0], lines[2][0])
        self.assertEqual(float(lines[1][0]), float(lines[2][0]))

    def test_bad_stream(self):
        for bad in [b"x", b"\0\0", b"\x80\x01", b"\0\0\x80\0"]:
            with self.assertRaises(ValueError):
                decode(bad, [(-1, 1)], 1, 1)


if __name__ == "__main__":
    unittest.main()
