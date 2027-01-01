import unittest
from dataclasses import replace
from fractions import Fraction as F

from experiment_gap import experiment_gap, verify_gap


FAIR = (F(1, 2), F(1, 2))
TRIANGLE = ((*FAIR, 0), (FAIR[0], 0, FAIR[1]), (0, *FAIR))
SILENT = ((1,),) * 3


class TestExperimentGap(unittest.TestCase):
    def test_menu_beats_classification(self):
        gap = experiment_gap(TRIANGLE, SILENT)
        self.assertEqual(gap.loss, F(1, 3))
        self.assertEqual(gap.prior, (F(1, 3),) * 3)
        self.assertEqual(experiment_gap(SILENT, TRIANGLE).loss, 0)

    def test_degenerate_columns(self):
        a = ((1, 0), (0, 1), (1, 0))
        b = ((*FAIR, 0, 0), (0, 0, 1, 0), (*FAIR, 0, 0))
        self.assertEqual(experiment_gap(a, b).loss, 0)
        self.assertEqual(experiment_gap(b, a).loss, 0)
        self.assertEqual(experiment_gap(SILENT, SILENT).loss, 0)

    def test_strictly_positive(self):
        # Each of five regimes is necessary. The last row balances two groups.
        a = tuple(tuple(F(1, 6) + F(i == j, 2) for j in range(3))
                  for i in (0, 0, 1, 1, 2))
        b = ((F(9, 16), F(7, 16)), (F(7, 16), F(9, 16))) * 2 + (FAIR,)
        self.assertEqual(experiment_gap(a, b).loss, F(1, 3))
        for i in range(5):
            self.assertLess(experiment_gap(a[:i] + a[i+1:], b[:i] + b[i+1:]).loss,
                            F(1, 3))

    def test_small_pair(self):
        t = F(1, 100003)
        a = 1 + t
        z = 1 + a + 1/a
        x, y, w = a/z, 1/z, 1/(a*z)
        left = ((x, y, w), (y, x, w))
        right = ((w, y, x), (y, w, x))
        self.assertEqual(experiment_gap(left, right).loss, t*t / (2*a*z))
        self.assertEqual(experiment_gap(right, left).loss, 0)

    def test_reject_corruption(self):
        gap = experiment_gap(TRIANGLE, SILENT)
        for bad in (replace(gap, loss=0), replace(gap, simulator=((1, 0, 0),)),
                    replace(gap, prior=(1, 0, 0)), replace(gap, simulator=((1,),)),
                    replace(gap, rewards=((0, 0, 0),) * 3)):
            with self.assertRaises(ValueError):
                verify_gap(TRIANGLE, SILENT, bad)

    def test_guards(self):
        for bad in ((), ((),), ((1,),), (FAIR, FAIR, (1,)), ((-1, 2),) * 3,
                    ((1.0,),) * 3, ((True,),) * 3, ((F(1, 3),),) * 3):
            with self.assertRaises(ValueError):
                experiment_gap(TRIANGLE, bad)
        with self.assertRaises(ValueError):
            experiment_gap(TRIANGLE, SILENT, pivot_limit=True)
        with self.assertRaises(ValueError):
            experiment_gap(TRIANGLE * 100, SILENT * 100)
        with self.assertRaises(RuntimeError):
            experiment_gap(TRIANGLE, SILENT, pivot_limit=1)
