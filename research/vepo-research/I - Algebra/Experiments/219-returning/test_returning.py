from unittest import TestCase

from delayed import Evidence
from returning import Pricing, separated


class ReturnTest(TestCase):
    def test_interaction(self):
        d, teams = separated()
        p = Pricing(d, teams, range(6))
        self.assertEqual(p.bounds(), (4, 5))
        self.assertEqual(sum(x.bit_count() for x in Evidence(d, teams, range(6)).schedule.values()), 5)
        self.assertEqual(len(p.observed), 1)

    def test_free(self):
        d, teams = separated()
        teams[4] = 1
        self.assertEqual(sum(x.bit_count() for x in Evidence(d, teams, range(6)).schedule.values()), 4)

    def test_reorder(self):
        d, teams = separated()
        p = Pricing(d, teams, [0, 3, 1, 2, 4, 5])
        self.assertEqual(p.bounds(), (5, 5))
        self.assertTrue(p.possible)
        self.assertFalse(p.observed)
