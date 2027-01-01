from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
import unittest

from forecast_plan import forecast
from panel_price import cost_curve
from stopped_price import stopped_price


def replay(node, votes):
    start = 0
    while node.width:
        end = start + node.width
        node = node.after(sum(votes[start:end]))
        start = end
    return start, sum(votes[:start])


class StoppedTests(unittest.TestCase):
    def setUp(self):
        self.rule = forecast(F(1, 2), F(3, 4), 64, 16, batches=2, width=3)
        self.curve = cost_curve(self.rule, F(1, 2), 64, 16)

    def test_local_optimum(self):
        table = stopped_price(self.rule, (41, 1), labeled=True)
        score = dict(table.scores)
        self.assertEqual(score, {(n, k): a - 16*k for n, a in ((1, 29), (4, 53))
                                 for k in range(n+1)})
        second = sum(F(comb(n, k), 2**(n+1)) * s**2 for (n, k), s in table.scores)
        self.assertEqual(second, 601)

    def test_all_correctness_strings(self):
        for width in (1, 2, 3):
            logger = forecast(F(1, 3), F(4, 5), 20, 60, batches=2, width=width)
            row = cost_curve(logger, F(1, 3), 20, 60)
            h = len(row) - 1
            for labeled in (False, True):
                table = stopped_price(logger, row, labeled=labeled)
                score = dict(table.scores)
                totals = Counter()
                for bits in product((0, 1), repeat=h):
                    for truth in (0, 1):
                        votes = [int(bit == truth) for bit in bits]
                        n, k = replay(logger, votes)
                        totals[sum(bits)] += score[n, sum(bits[:n]) if labeled else k]
                for j in range(h+1):
                    target = row[j] if labeled else (row[j]+row[h-j])/2
                    self.assertEqual(totals[j], 2*comb(h, j)*target)

    def test_prices(self):
        table = stopped_price(self.rule, self.curve, labeled=True)
        for triples, answer in [
            (((64, 192), (1, 12, 54, 108, 81)), "buy"),
            (((8, 24), (1, 4, 6, 4, 17)), "decline"),
        ]:
            hist = {(n, i): 100000*v for n, row in zip((1, 4), triples)
                    for i, v in enumerate(row)}
            self.assertEqual(table.bound(hist).compare(8), answer)
            self.assertEqual(table.bound({(1, 0): 1}).compare(8), "uncertain")

    def test_invalid_logs(self):
        table = stopped_price(self.rule, self.curve, labeled=False)
        for data in ({}, {(1, 1): 3}, {(4, 2): -1}, {(1, 0): True}, {(True, 0): 2}):
            with self.assertRaises(ValueError):
                table.bound(data)
        with self.assertRaises(ValueError):
            stopped_price(self.rule, [1]*6, labeled=True)
        with self.assertRaises(TypeError):
            stopped_price(self.rule, [1], labeled=0)
        idle = self.rule.after(0)
        self.assertEqual(stopped_price(idle, (2,), labeled=True).bound({(0, 0): 4}).lower, 2)
