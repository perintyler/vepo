from itertools import product
from unittest import TestCase

from probes import discover


def oracle(winners):
    return lambda scores: max(winners, key=lambda x: sum(row[t] for row, t in zip(scores, x)))


class ProbeTests(TestCase):
    def test_single_failure(self):
        w = [x for x in product(range(2), repeat=5) if x[0] <= x[4]]
        z = discover([2]*5, oracle(w))
        self.assertEqual(z.blocks, ((0, 4), (1,), (2,), (3,)))
        self.assertGreater(z.prefix_calls, 0)

    def test_pair_failure(self):
        w = [(0, 0), (0, 1), (1, 0)]
        z = discover([2]*2, oracle(w))
        self.assertEqual(z.blocks, ((0, 1),))
        self.assertEqual(z.pair_calls, 1)

    def test_affine(self):
        w = [(a, a, b, b) for a in range(3) for b in range(2)]
        z = discover([3, 3, 2, 2], oracle(w))
        self.assertEqual(z.blocks, ((0, 1), (2, 3)))
        self.assertEqual(z.rank, 3)

    def test_no_choices(self):
        self.assertEqual(discover([], oracle([()])).blocks, ())
        self.assertEqual(discover([3]*5, oracle([(0,)*5])).calls, 3)
        with self.assertRaises(ValueError):
            discover([2], lambda _: (3,))
