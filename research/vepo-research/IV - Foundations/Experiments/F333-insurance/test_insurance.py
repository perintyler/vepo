from fractions import Fraction
from unittest import TestCase

from insurance import plan


class InsuranceTests(TestCase):
    def test_balanced_and_needs_a_coin(self):
        result = plan((3,), (None, (1, 1)))
        self.assertEqual(result.optima, (Fraction(1, 2), 0))
        self.assertEqual(result.regret, Fraction(1, 4))
        self.assertEqual(result.dual_weight, Fraction(1, 2))
        self.assertEqual({c.tree.index for c in result.choices}, {0, 1})
        for c in result.choices:
            self.assertEqual(c.probability, Fraction(1, 2))
            self.assertIsNone(c.tree.on)
            self.assertIsNone(c.tree.off)

    def test_constant_or_spare_check(self):
        for edges in ((), (0,), (1,), (2,), (1, 1)):
            result = plan(edges, ((3, 4), None))
            self.assertEqual(result.regret, 0)
            self.assertEqual(result.optima, (0, 0))
            self.assertEqual(len(result.choices), 1)

    def test_degenerate_interval(self):
        result = plan((7,), (None, (0, 0, 0, 5), (0, 0, 0, 5)))
        self.assertEqual(result.optima, (1, 1))
        self.assertEqual(result.regret, 0)

    def test_majority(self):
        tables = (None, (1,) * 4, (1,) * 4)
        result = plan((3, 5, 6), tables)
        self.assertEqual(result.regret, Fraction(1, 4))
        for j in range(2):
            cost = sum(c.probability * c.risks[j] for c in result.choices)
            self.assertEqual(cost, result.regret + result.optima[j])

    def test_pairwise_compatible_but_impossible(self):
        # With bit 3 fixed, all three pairs would have to disagree.
        t = (0, 1, 1, 0) * 2
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            plan((7,), (t, t, t, None))

    def test_inconsistent_edge_sums(self):
        with self.assertRaisesRegex(ValueError, "edge sums"):
            plan((7,), (None, (1, 0, 0, 0), (0, 1, 0, 0)))

    def test_invalid_inputs(self):
        for tables in ([], (None,), (None,) * 9, (None, None), ((1, 1),) * 2,
                       (None, (1,)), (None, (0, 0)), (None, (True, 1)),
                       (None, (2**63, 0)), (None, (2, -1)), (None, [1, 1]),
                       (None, (2,) * 4, (1,) * 4)):
            with self.assertRaises(ValueError):
                plan((1,), tables)
        for edges in ([1], (True,), (4,), (-1,), (1,) * 257):
            with self.assertRaises(ValueError):
                plan(edges, (None, (1, 1)))
