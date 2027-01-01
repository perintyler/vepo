from fractions import Fraction as F
from itertools import product
from math import comb
import unittest

from agreement_design import agreement_design


class AgreementTests(unittest.TestCase):
    def test_all_paths(self):
        for h in range(2, 7):
            plan = agreement_design(h, 12)
            by_count = [F(0)]*(h+1)
            second = cost = F(0)
            for bits in product((0, 1), repeat=h):
                mass = F(1, 2**h)
                for t in range(1, h+1):
                    action = plan.after(t, sum(bits[:t]))
                    p = action.stop_probability
                    self.assertTrue(0 <= p <= 1)
                    stop = mass*p
                    cost += t*stop
                    second += stop*action.score**2
                    by_count[sum(bits)] += stop*action.score
                    mass -= stop
                self.assertEqual(mass, 0)
            for j in range(h+1):
                pair = F((2*j-h)**2-h, h*(h-1))
                self.assertEqual((by_count[j]+by_count[h-j])*2**(h-1), comb(h, j)*pair)
            self.assertEqual(cost, plan.expected_replies)
            self.assertEqual(cost*second*plan.information, 1)
            self.assertTrue(F(h-1, 2) <= plan.information <= plan.upper)

    def test_four(self):
        plan = agreement_design(4, 32)
        self.assertEqual(plan.dual[0], 1)
        self.assertLessEqual((F(9, 2)-plan.upper)**2, 8)
        self.assertGreaterEqual((F(9, 2)-plan.information)**2, 8)
        self.assertGreater(plan.information, F(5, 3))
        self.assertTrue(0 < plan.after(2, 1).stop_probability < 1)

        # Independent exhaustive dual check on ordered strings.
        def nets(bits):
            n = len(bits)
            pair = (sum(bits)**2 - n)//2
            fourth = 1 if n == 4 else 0
            for v in bits:
                fourth *= v
            yield (pair + plan.dual[1]*fourth)**2 - plan.upper*n
            if n < 4:
                for a in nets(bits + (-1,)):
                    for b in nets(bits + (1,)):
                        yield (a+b)/2

        self.assertEqual(max(nets((-1,))) + max(nets((1,))), 0)

    def test_monotone_certificate(self):
        small = agreement_design(6, 2)
        larger = agreement_design(6, 16)
        self.assertLessEqual(small.information, larger.information)
        self.assertGreaterEqual(small.upper, larger.upper)
        self.assertEqual(agreement_design(2).information, F(1, 2))

    def test_invalid(self):
        for h, n in ((True, 2), (1, 1), (17, 1), (2, False), (2, 129), (3, 0)):
            with self.assertRaises(ValueError):
                agreement_design(h, n)
        plan = agreement_design(2)
        for args in ((0, 0), (1, 2), (1, -1), (True, 1), (3, 0)):
            with self.assertRaises(ValueError):
                plan.after(*args)
