import unittest
from fractions import Fraction as F
from math import comb

from portfolio_fit import _basis, _scores, plan


def distribution(t, u):
    return tuple(comb(t, j)*u**j*(1-u)**(t-j) for j in range(t+1))


def loss(m, k, u):
    return F(k, m) + 5*(1-u)**k


class PortfolioTests(unittest.TestCase):
    def test_coefficients(self):
        for t in (1, 3, 6):
            for d in (0, t//2, t):
                basis = tuple(_basis(t, d))
                for k in range(15):
                    scores, bias = _scores(t, k, basis)
                    for u in (F(0), F(1, 5), F(3, 4), F(1)):
                        mean = sum(x*y for x, y in zip(scores, distribution(t, u)))
                        self.assertLessEqual(abs(mean-(1-u)**k), bias)
                        if k <= t:
                            self.assertEqual(bias, 0)

    def test_rational_histograms(self):
        for u in (F(0), F(1, 4), F(1, 2), F(1)):
            t, m = 16, 32
            hist = tuple(int(4**t*v) for v in distribution(t, u))
            fit = plan(m, hist, degree=10, max_work=15000)
            opt = min(loss(m, k, u) for k in range(m+1))
            self.assertLessEqual(loss(m, fit.early, u)-opt, fit.regret)
            self.assertLess(fit.regret, F(1, 10))
            for row in fit.bands:
                self.assertLessEqual(row.lower, loss(m, row.early, u))
                self.assertGreaterEqual(row.upper, loss(m, row.early, u))

    def test_finite_coverage(self):
        # Exact joint probability of failed simultaneous coverage over
        # all width-one histograms, with the same samples used for each k.
        u, m = F(1, 3), 5
        for risk in (1, 3):
            bad = F(0)
            for i, prob in enumerate(distribution(32, u)):
                fit = plan(m, (32-i, i), degree=1, risk_bits=risk,
                           stride=2, max_work=1000)
                self.assertEqual(tuple(b.early for b in fit.bands), (0, 2, 4, 5))
                if any(not b.lower <= loss(m, b.early, u) <= b.upper for b in fit.bands):
                    bad += prob
                else:
                    opt = min(loss(m, k, u) for k in range(m+1))
                    self.assertLessEqual(loss(m, fit.early, u)-opt, fit.regret)
            self.assertLessEqual(bad, F(1, 2**risk))

    def test_small_and_noisy(self):
        fit = plan(4, (1, 0), degree=0, stride=5, max_work=50)
        self.assertEqual(fit.early, 0)
        self.assertEqual(fit.bands[0].upper, 5)
        for i in range(7):
            obs = tuple(10**8 if j == i else 0 for j in range(7))
            for b in plan(16, obs, degree=6, max_work=3000).bands:
                self.assertTrue(0 <= b.lower <= b.upper <= 6)

    def test_bad_input(self):
        for hist in ((), (1,), (0, 0), (1, True), (1, -1), [0, 1]):
            with self.assertRaises(ValueError):
                plan(10, hist, degree=1, max_work=1000)
        for m, degree, stride, risk, work in ((0, 1, 1, 1, 100), (2, 2, 1, 1, 100),
                                             (1, 1, False, 1, 100), (2, 1, 1, 0, 100),
                                             (10**12, 1, 1, 1, 100)):
            with self.assertRaises(ValueError):
                plan(m, (1, 0), degree=degree, stride=stride, risk_bits=risk, max_work=work)
