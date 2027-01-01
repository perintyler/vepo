import unittest
from fractions import Fraction as F
from itertools import product

from pair_design import Design, optimize


class PairDesignTests(unittest.TestCase):
    def test_one_axis(self):
        p = optimize(1, 10000)
        self.assertEqual(p.coefficients, (F(-1, 6), F(7, 6)))
        self.assertEqual(p.bounds(), (F(69, 200),)*2)
        for y in product((False, True), repeat=8):
            total = 0
            for i in range(8):
                for j in range(7):
                    stream = iter((0, i, 0, j))
                    total += p.sample(lambda pair: tuple(y[h] for h in pair),
                                      draw=lambda _: next(stream))
            self.assertEqual(total/56, F((2*sum(y)-8)**2-16, 48))

    def test_certificate(self):
        p = optimize(8, 9**8)
        lo, hi = p.bounds()
        self.assertEqual(lo, hi)
        self.assertLess(hi, F(3, 7)**8 + F(1, 3)**8)
        short = optimize(8, 9**8, pivots=1)
        a, b = short.bounds()
        self.assertLessEqual(a, lo)
        self.assertGreaterEqual(b, hi)
        self.assertLess(a, b)

    def test_distance(self):
        # The zero dual always certifies a lower bound of zero.
        p = Design(25, (F(0), F(-1), F(2)), (F(0),)*3)
        for ticket, h, expected in [(0, 1, -3), (1, 2, 3), (2, 2, 3)]:
            def inspect(pair):
                x, y = pair
                self.assertEqual((x//8 != y//8) + (x%8 != y%8), h)
                return False, False

            stream = iter([ticket, 63, 0, 6, 0, 6])
            self.assertEqual(p.sample(inspect, draw=lambda _: next(stream)), expected)

    def test_constant_and_invalid(self):
        p = optimize(3, 1, pivots=0)
        self.assertEqual(p.sample(lambda _: self.fail()), 1)
        with self.assertRaises(ValueError):
            Design(100, (F(1), F(0)), (F(1), F(0))).bounds()
        with self.assertRaises(ValueError):
            optimize(True, 10)
        q = Design(100, (F(0), F(1)), (F(0), F(0)))
        with self.assertRaises(ValueError):
            q.sample(lambda _: (True, None), draw=lambda _: 0)
        with self.assertRaises(ValueError):
            q.sample(lambda _: (True, False), draw=lambda _: True)
