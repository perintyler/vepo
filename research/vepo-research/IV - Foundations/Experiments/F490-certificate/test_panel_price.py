from fractions import Fraction as F
from math import comb
import unittest

from forecast_plan import Decision, forecast
from panel_price import cost_curve, certify


def conditional(node, truth, q):
    if node.action == "stay":
        return 18 if truth else 0
    if node.action == "move":
        return 0 if truth else 51
    p = q if truth else 1 - q
    w = node.width
    return F(1, 3) + w + sum(
        comb(w, j) * p**j * (1 - p)**(w - j) * conditional(node.after(j), truth, q)
        for j in range(w + 1)
    )


class PanelPriceTests(unittest.TestCase):
    def setUp(self):
        self.rule = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
        self.curve = cost_curve(self.rule, F(1, 2), 64, 16)

    def test_padding_and_repricing(self):
        self.assertEqual(self.curve, (F(85, 2), F(69, 2), F(21, 2), F(9, 2), F(5, 2)))
        for prior in (0, F(2, 3), 1):
            for b in (0, 1, 2, 3):
                rule = forecast(F(1, 2), F(3, 4), 64, 16, batches=b, width=3)
                row = cost_curve(rule, prior, 51, 18, setup=F(1, 3))
                n = len(row) - 1
                for q in (F(1, 2), F(3, 4), F(5, 6), F(1)):
                    true_cost = prior * conditional(rule, True, q)
                    true_cost += (1 - prior) * conditional(rule, False, q)
                    self.assertEqual(true_cost, sum(
                        comb(n, i) * q**i * (1 - q)**(n-i) * c for i, c in enumerate(row)
                    ))

    def test_purchase_reversal(self):
        for hist, cost, expected in (
            ([1, 12, 54, 108, 81], F(107, 16), "buy"),
            ([1, 4, 6, 4, 17], F(19, 2), "decline"),
        ):
            interval = certify(self.curve, [v * 1000 for v in hist], labeled=True)
            self.assertLessEqual(interval.lower, cost)
            self.assertGreaterEqual(interval.upper, cost)
            self.assertEqual(interval.compare(8), expected)
            self.assertEqual(certify(self.curve, hist, labeled=True).compare(8), "uncertain")

    def test_score_and_symmetry(self):
        # Exact marginal histograms at q=3/4 with many nominal panels.
        for m in (2, 4, 6):
            hist = [10000 * comb(m, j) * 3**j for j in range(m + 1)]
            scores = [tuple(range(m + 1)), tuple(j*j - 3 for j in range(m + 1))]
            for labeled in (True, False):
                result = certify(self.curve, hist, labeled=labeled, scores=scores)
                self.assertLessEqual(result.lower, self.rule.cost)
                self.assertGreaterEqual(result.upper, self.rule.cost)
                if not labeled:
                    self.assertEqual(result, certify(self.curve, reversed(hist),
                                                     labeled=False, scores=scores))
        sure = certify((4,), [2, 3], labeled=False)
        self.assertEqual((sure.lower, sure.upper, sure.compare(4)), (4, 4, "uncertain"))

    def test_invalid(self):
        for hist in ([0, 0], [1, -1], [1], [True, 2]):
            with self.assertRaises(ValueError):
                certify(self.curve, hist, labeled=True)
        with self.assertRaises(ValueError):
            certify(self.curve, [1, 1], labeled=True, scores=[[1]])
        with self.assertRaises(ValueError):
            certify((0, 1), [100000, 0], labeled=True)
        with self.assertRaises(ValueError):
            cost_curve(Decision(F(0), "ask"), 1, 0, 0)
        with self.assertRaises(ValueError):
            cost_curve(self.rule, 1, 0, 0, worker=-1)
        with self.assertRaises(TypeError):
            cost_curve(self.rule, .5, 1, 2)
