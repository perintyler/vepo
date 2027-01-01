from unittest import TestCase

from causal import Causal
from checkplan import Rings, evidence, violation


class CheckPlan(TestCase):
    def test_hidden(self):
        g = Rings([(1,), (-1, 2)])
        z = Causal(g.down, g.teams, g.traces)
        result = violation(z, g.receiver, g.cuts(z))
        self.assertIsNotNone(result)
        j, path = result
        self.assertEqual(j, len(g.down)-1)
        self.assertFalse(evidence(z, g.receiver, g.cuts(z), path) & 1)

    def test_contradiction(self):
        g = Rings([(1,), (-1,)])
        z = Causal(g.down, g.teams, g.traces)
        self.assertIsNone(violation(z, g.receiver, g.cuts(z)))

    def test_invalid(self):
        self.assertRaises(ValueError, Rings, [(1, -1)])
