import unittest
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod

from moment_panel import Panel, even_score


class PanelTest(unittest.TestCase):
    def test_subset_average(self):
        for size in range(2, 10):
            for r in range(1, size // 2 + 1):
                for yes in range(size + 1):
                    signs = [1] * yes + [-1] * (size - yes)
                    direct = sum(map(prod, combinations(signs, 2 * r)))
                    self.assertEqual(even_score(size, yes, r), F(direct, comb(size, 2 * r)))

    def test_exact_expectation(self):
        # N=8. A four-sign tape covers every possible gate prefix.
        for r, b, a in product((1, 2), (1, 2), (2, 4)):
            plan = Panel(8 * (r + 2), b, F(1, 64), r, a)
            levels = plan.levels()
            total = sum(w for _, w in levels)
            for p in (F(1, 2), F(1, 3), F(1)):
                mean = F(0)
                start = 0
                for n, w in levels:
                    for tape in product((0, 1), repeat=4):
                        t = sum(tape)
                        prob = F(w, total) * p**t * (1 - p)**(4 - t)
                        for y in range(r * n + 1):
                            rounds = []
                            stream = iter(tape)

                            def buy(widths):
                                ans = []
                                if not rounds:
                                    self.assertEqual(widths[0], r * n)
                                    ans.append(y)
                                    widths = widths[1:]
                                rounds.append(widths)
                                for width in widths:
                                    ans.append(sum(next(stream) for _ in range(width)))
                                return ans

                            score = plan.run(lambda _: start + w - 1, buy)
                            self.assertLessEqual(len(rounds), b)
                            mass = comb(r*n, y) * p**y * (1-p)**(r*n-y)
                            mean += prob * mass * score
                    start += w
                self.assertEqual(mean, (2*p - 1)**(2*r))

    def test_budget_and_coupling(self):
        for r, b in product((1, 2, 4), (1, 2, 3, 8)):
            panel = Panel(1024 * (r + 2), b, F(1, 1024**r), r, 2)
            offset = 0
            for n, weight in panel.levels():
                for unanimous in (False, True):
                    batches = []

                    def buy(widths):
                        self.assertTrue(all(w > 0 for w in widths))
                        batches.append(sum(widths))
                        return [w if unanimous else w//2 for w in widths]

                    z = panel.run(lambda _: offset, buy)
                    self.assertLessEqual(len(batches), b)
                    self.assertLessEqual(sum(batches), panel.cap)
                    if unanimous and n > 2:
                        self.assertEqual(z, 0)
                offset += weight

    def test_fallback_and_sparse(self):
        self.assertEqual(Panel(4, 2, F(1, 20), 2).run(lambda _: 0, lambda _: [3]), -1)
        p = Panel(3 << 50, 100, F(1, 1 << 50))
        self.assertEqual(p.levels()[0][0], 16)
        self.assertEqual(p.levels()[-1][0], 1 << 50)
        self.assertEqual(p.run(lambda _: 0, lambda widths: widths) > 0, True)

    def test_invalid(self):
        for args in [(2, 0, F(1, 8)), (2, 1, .1), (3, 1, F(1, 8), 2),
                     (6, 1, F(1, 8), 1, False), (3, 1, F(1, 3))]:
            with self.assertRaises(ValueError):
                Panel(*args)
        panel = Panel(2, 1, F(1, 4))
        for bad in ([], [True], [1, 0], [-1], [3]):
            with self.assertRaises(ValueError):
                panel.run(lambda _: 0, lambda _: bad)
        with self.assertRaises(ValueError):
            panel.run(lambda t: t, lambda widths: widths)
        with self.assertRaises(ValueError):
            even_score(2, 0, 2)
