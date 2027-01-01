import unittest
from fractions import Fraction as F

from batch_learning import learn, _sqrt_up, _upper


class HistoryTests(unittest.TestCase):
    def test_marginals_reverse_choice(self):
        rows = (3,)*360 + (4,)*280 + (0,)*152 + tuple(range(8))
        r = ("any", 0, 1, 2)
        a = learn(r, 3, rows, 2, model="joint")
        b = learn(r, 3, rows, 2, model="independent")
        self.assertEqual(a.batch.selected, (0, 2))
        self.assertEqual(a.batch.probability, F(323, 400))
        self.assertEqual(b.batch.selected, (0, 1))
        self.assertEqual(b.batch.probability, F(28119, 40000))
        self.assertLess(a.regret_bound, F(1, 8))

    def test_smoothing_and_caps(self):
        for mode in ("independent", "joint"):
            for b in (0, 1):
                a = learn(0, 1, (1,), b, model=mode)
                self.assertEqual(a.chosen_lower, b)
                self.assertEqual(a.regret_bound, 0)
        rule = ((3, 5, 6), 0, 1, 2)
        a = learn(rule, 3, (0, 7, 7, 0), 2, model="joint")
        self.assertEqual(a.batch.forced_false, F(1, 2))
        self.assertEqual(a.batch.forced_true, F(1, 2))
        b = learn(rule, 3, (7,)*20, 2, model="independent", epsilon=F(1, 3))
        self.assertEqual(b.smoothing_error, F(2, 441))
        self.assertLessEqual(b.chosen_lower, b.optimum_upper)
        self.assertEqual(b.optimum_upper, 1)

    def test_exact_outward_rounding(self):
        for x in (F(0), F(1), F(1, 2), F(3, 1 << 99)):
            r = _sqrt_up(x)
            self.assertGreaterEqual(r*r, x)
            if x:
                self.assertLess((r - F(1, 1 << 32))**2, x)
        self.assertEqual(_upper(F(1), 100, F(4)), 1)
        self.assertLess(_upper(F(0), 1000, F(4)), F(1, 300))

    def test_reject(self):
        r = ("all", 0, 1)
        for rows in ((), (True,), (-1,), (4,), [0]):
            with self.assertRaises(ValueError):
                learn(r, 2, rows, 1, model="joint")
        for kwargs in (dict(delta=0.1), dict(limit=1), dict(epsilon=F(1, 4))):
            with self.assertRaises(ValueError):
                learn(r, 2, (3,), 1, model="joint", **kwargs)
        with self.assertRaises(ValueError):
            learn(("any", 0, 0), 2, (0,), 1, model="joint")
        with self.assertRaises(ValueError):
            learn(r, 2, (3,), 1, model="auto")
        with self.assertRaisesRegex(ValueError, "work limit"):
            big = ("any", *(("any", i, i+1, i+2, i+3) for i in range(0, 16, 4)))
            learn(big, 16, (0,), 8, model="joint")
