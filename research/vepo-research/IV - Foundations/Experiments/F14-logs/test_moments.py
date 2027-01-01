from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, prod
from unittest import TestCase, main

from moments import burst_model, coefficients, recommend


class TestMoments(TestCase):
    def test_polynomials(self):
        for k in range(1, 12):
            for d in range(1, k+1):
                factor, weights = coefficients(k, d)
                for c in range(k+1):
                    score = sum(w * comb(c, i) for i, w in enumerate(weights, 1))
                    self.assertTrue(factor * bool(c) <= score <= bool(c))
                nodes = burst_model(k, d)
                for i in range(1, d+1):
                    self.assertEqual(sum(w*p**i for p, w in nodes), -Q(1, k) if i == 1 else 0)

    def test_actual_payoff(self):
        for worlds in product(range(8), repeat=3):
            def joint(indices):
                return Q(sum(all(w >> i & 1 for i in indices) for w in worlds), 3)

            def payoff(team):
                return Q(sum(any(w >> i & 1 for i in team) for w in worlds), 3)

            optimum = max(map(payoff, combinations(range(3), 2)))
            for d in (1, 2):
                team, lo, hi, factor = recommend(3, 2, d, joint)
                self.assertTrue(lo <= payoff(team) <= hi)
                self.assertGreaterEqual(payoff(team), optimum * factor)

    def test_independent(self):
        rates = [Q(1, 3), Q(2, 3), Q(1, 2), Q(1, 4)]
        for d in (1, 2):
            team, *_ = recommend(4, 2, d, lambda t: prod(rates[i] for i in t))
            self.assertEqual(team, (1, 2))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            coefficients(4, 5)
        with self.assertRaises(ValueError):
            recommend(3, 2, 1, lambda t: 2)


if __name__ == "__main__":
    main()
