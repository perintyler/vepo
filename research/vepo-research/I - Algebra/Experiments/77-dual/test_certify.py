"""Global additive guarantees against all equivalent linked programs."""

import unittest

from certify import certify_once
from linked import linked_difference
from split import optimize_linked


class CertificateTests(unittest.TestCase):
    def test_disjoint(self):
        p = [(None, '', 'abc'), ('a',), ('y', 'bb', 'aa'), (0, 'a', 'bc')]
        c = certify_once(p, 4)
        self.assertTrue(c.optimal)
        self.assertIsNone(linked_difference(p, c.plan))

    def test_sharp(self):
        p = [('x',), (0, 'xa', 'ay'), ('y',)]
        for weight in range(1, 6):
            for h in range(1, 5):
                for e in range(5):
                    price = {'x': h, 'a': weight, 'y': h}.get
                    c = certify_once(p, h, extra=e, token_cost=price)
                    best = optimize_linked(p, h, extra=e, token_cost=price)
                    cost = sum(h + (e if len(g) == 3 else 0) +
                               sum(price(x) for w in (g if len(g) == 1 else g[1:]) for x in w)
                               for g in best)
                    self.assertEqual(c.lower, cost)
                    self.assertEqual(c.cost - c.lower, max(0, weight - e))

    def test_fallback(self):
        p = [('x', 'ab', 'ba')]
        self.assertTrue(certify_once(p, extra=1).optimal)
        c = certify_once(p, extra=1, max_matches=0)
        self.assertFalse(c.optimal)
        self.assertLessEqual(c.lower, c.cost)

    def test_inert(self):
        c = certify_once([(0, 'ab', 'ab')])
        self.assertTrue(c.optimal)
        self.assertEqual(c.cost, 3)
        self.assertEqual(certify_once([]).cost, 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            certify_once([(0, '', 'a')] * 2)
        with self.assertRaises(ValueError):
            certify_once([('a',)], token_cost=lambda x: 0)
