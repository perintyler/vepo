from unittest import TestCase

from causal import Causal
from quantified import Quantified


class QuantifiedTest(TestCase):
    def test_kill(self):
        g = Quantified([(1, 2), (1, -2)], 1)
        self.assertEqual(Causal(g.down, g.teams, g.traces).cost, g.budget)

    def test_extension(self):
        g = Quantified([(1, 2), (-1, -2)], 1)
        self.assertGreater(Causal(g.down, g.teams, g.traces).cost, g.budget)

    def test_invalid(self):
        self.assertRaises(ValueError, Quantified, [(1, 1)], 1)
