from unittest import TestCase

from causal import Causal, cover, feasible
from crossed import Crossed


class CausalTests(TestCase):
    def test_crossed(self):
        g = Crossed(2, 3)
        seqs = [g.order(0), g.order(1)]
        z = Causal(g.down, g.teams, seqs)
        self.assertEqual(z.cost, 34)
        self.assertGreater(z.cycles, 0)
        self.assertGreater(Causal(g.down, g.teams, seqs, relax=True).cost, z.cost)

    def test_cycles(self):
        self.assertFalse(feasible([1, 2, 5, 10], [(2, 1), (3, 0)]))
        self.assertTrue(feasible([1, 2, 5, 10], [(1, 2), (3, 0)]))

    def test_weight(self):
        self.assertEqual(cover([3, 5], [3, 1, 1], 100)[:2], (2, 6))
        self.assertRaises(OverflowError, cover, [1], [1], 0)
