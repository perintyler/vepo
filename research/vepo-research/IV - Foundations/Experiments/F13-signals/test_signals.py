"""Check the channel bounds against independently calculated LP certificates."""
from fractions import Fraction as Q
from itertools import product, combinations
from math import prod
from unittest import TestCase, main

from signals import bounds, certificate


def verify(channel, m, h):
    n = len(channel[0])
    optimum, primal, dual = certificate(channel, m, h)
    _, additive, ceiling = bounds(channel, m, h)
    if not (additive <= optimum <= ceiling and min(primal.values()) > 0 and
            min(dual.values()) > 0 and sum(dual.values()) == optimum):
        raise AssertionError("invalid objective")

    def probability(mask):
        return max(sum(p for i, p in enumerate(row) if mask >> i & 1) for row in channel)

    def hit(k, mask):
        return 1 - prod(1 - Q(count, m) for i, count in enumerate(k) if mask >> i & 1)

    if any(mask < 1 or mask >= 1 << n for mask in primal):
        raise AssertionError("invalid mask")
    if any(len(k) != n or sum(k) > h or min(k) < 0 or max(k) > m for k in dual):
        raise AssertionError("invalid budget")
    if sum(probability(mask) * d for mask, d in primal.items()) != optimum:
        raise AssertionError("invalid reward")
    for k in product(range(m + 1), repeat=n):
        if sum(k) <= h and sum(d * hit(k, mask) for mask, d in primal.items()) > 1:
            raise AssertionError("infeasible primal")
    for mask in range(1, 1 << n):
        if sum(y * hit(k, mask) for k, y in dual.items()) < probability(mask):
            raise AssertionError("infeasible dual")
    return optimum


class TestSignal(TestCase):
    def test_same_information(self):
        edges = [[Q(int(i in e), 2) for i in range(4)] for e in combinations(range(4), 2)]
        pairs = [edges[0]] * 3 + [edges[-1]] * 3
        self.assertEqual(bounds(edges, 1, 2), bounds(pairs, 1, 2))
        self.assertEqual(verify(edges, 1, 2), Q(6, 5))
        self.assertEqual(verify(pairs, 1, 2), 1)
        self.assertEqual(verify(edges, 2, 3), Q(3, 2))

    def test_controls(self):
        for m, h in ((1, 1), (1, 2), (2, 3), (2, 7)):
            self.assertEqual(verify([[0, 1, 0]], m, h), 1)
            self.assertEqual(verify([[1, 0], [0, 1]], m, h), max(1, Q(2 * m, h)))

    def test_reject(self):
        for matrix in ([], [[]], [[1, 0], [1]], [[-1, 2]], [[1, 2]]):
            with self.assertRaises(ValueError):
                certificate(matrix, 1, 1)
        with self.assertRaises(ValueError):
            certificate([[1]], 2, 1)


if __name__ == "__main__":
    main()
