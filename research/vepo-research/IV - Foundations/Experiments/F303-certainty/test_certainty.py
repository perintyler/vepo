import unittest
from fractions import Fraction as F

from certainty import plan


class CertaintyTests(unittest.TestCase):
    def test_direct(self):
        self.assertEqual(plan(0, (F(2, 5),), 1).forced_true, F(2, 5))
        self.assertEqual(plan(("all", 0, 1), (F(1, 2),) * 2, 0).probability, 0)
        priors = (F(1, 10), F(9, 10))
        self.assertEqual(plan(("all", 0, 1), priors, 1).selected, (0,))
        self.assertEqual(plan(("any", 0, 1), priors, 1).selected, (1,))

    def test_rare_and_impossible(self):
        p = F(1, 2**30)
        rule = ((3, 5, 6), 0, 1, 2)
        self.assertEqual(plan(rule, (p,) * 3, 1).upper_bound, 0)
        both = plan(rule, (p,) * 3, 2)
        self.assertEqual(both.forced_true, p*p)
        self.assertEqual(both.forced_false, (1-p)**2)

    def test_context(self):
        priors = tuple(F(x, 10) for x in (3, 4, 4, 5, 1, 8, 3))
        rule = ("any", ("any", ("all", 0, 1),
                        ("all", ("any", 2, ("all", 3, 4)), 5)), 6)
        best = plan(rule, priors, 3)
        self.assertEqual(best.probability, F(131, 250))
        self.assertEqual(best.selected, (2, 5, 6))
        self.assertEqual(best.upper_bound, best.probability)
        partial = plan(rule, priors, 3, epsilon=F(1, 2))
        self.assertLessEqual(best.probability, partial.upper_bound)
        self.assertLessEqual(partial.upper_bound, 2 * partial.probability)

    def test_hull(self):
        s = F(99, 100)
        p = ((s*s-s/2)/(1-s/2), s/2, F(1, 2), s/2)
        rule = ((3, 5, 10, 9), 0, 1, 2, 3)
        exact = plan(rule, p, 2)
        trim = plan(rule, p, 2, epsilon=F(1, 10))
        self.assertEqual(exact.probability, p[0]*p[1]+1-s*s)
        self.assertGreater(trim.upper_bound, trim.probability)
        self.assertGreaterEqual(trim.upper_bound, exact.probability)

    def test_invalid(self):
        p = (F(1, 2),) * 2
        for rule in (("all", 0, 0), ((), 0, 1), ("any", 0, 2),
                     ((4,), 0, 1), ("xor", 0, 1), 0, True):
            with self.assertRaises(ValueError):
                plan(rule, p, 1)
        for priors in ((), (F(1),), (0.5,), (F(1, 2**33),), p*33):
            with self.assertRaises(ValueError):
                plan(0, priors, 1)
        for opts in (dict(limit=1), dict(epsilon=F(1)), dict(epsilon=0.1)):
            with self.assertRaises(ValueError):
                plan(("all", 0, 1), p, 1, **opts)
