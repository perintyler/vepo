from fractions import Fraction as Q
from math import comb
from unittest import TestCase, main

from sampling import estimate, half_table, score_table


class TestSampling(TestCase):
    def test_distinct(self):
        for d in (1, 2, 16, 51, 52, 64, 128):
            scores, bias = half_table(d)
            self.assertTrue(min(scores) >= 0 and max(scores) <= 2 and scores[0] == 0)
            errors = []
            for t in range(2*d+1):
                freq = [comb(d, j) * comb(d, t-j) if 0 <= t-j <= d else 0
                        for j in range(d+1)]
                self.assertEqual(sum(freq), comb(2*d, t))
                mean, _ = estimate(scores, freq)
                errors.append(abs(mean - int(t > 0)))
            self.assertEqual(max(errors), bias)

    def test_replacement(self):
        for n, d, order in ((16, 6, 7), (64, 52, None)):
            scores, bias = score_table(n, d, order)
            for t in range(n+1):
                counts = [comb(d, j) * t**j * (n-t)**(d-j) for j in range(d+1)]
                mean, span = estimate(scores, counts)
                self.assertTrue(int(t > 0) - bias <= mean <= int(t > 0))
                self.assertEqual(span, max(scores) - min(scores))

    def test_input(self):
        with self.assertRaises(ValueError):
            half_table(0)
        with self.assertRaises(ValueError):
            score_table(32, 4)
        for invalid in ([1], [0, 0], [-1, 2]):
            with self.assertRaises(ValueError):
                estimate((Q(0), Q(1)), invalid)


if __name__ == "__main__":
    main()
