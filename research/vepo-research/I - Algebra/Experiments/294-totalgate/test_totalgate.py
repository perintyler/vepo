import unittest

from contextual import selectors
from pooled import profiles
from totalgate import Selector, context, distinguish_total


class Total(unittest.TestCase):
    def test_schedule(self):
        x, y, _ = selectors(2)
        a, b = profiles(x, 3), profiles(y, 3)
        side, p, plan = distinguish_total(a, b)
        self.assertTrue(side)
        self.assertEqual(tuple(plan.worst-x for x in plan.charges()), p[:-2])
        self.assertIsNone(distinguish_total(a, a))
        for g in plan.gates:
            self.assertTrue(g.accepts(lambda k: k[0] == 'key'))
            self.assertFalse(g.accepts(lambda k: k[0] == 'key' and k[1] != 0))

    def test_odd(self):
        g = Selector(1, 2, 1, 1, 3)
        self.assertEqual([g.label(i) for i in range(6)], [0, 1, 0, 2, 0, 1])
        self.assertEqual(g.bits, 10)
        self.assertEqual(context((1, 1)).worst, 1)
