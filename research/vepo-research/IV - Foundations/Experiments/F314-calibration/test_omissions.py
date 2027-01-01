import unittest
from fractions import Fraction as F

from omissions import calibrate, pilot_order, resolve, _cutoff, _onset


class OmissionTests(unittest.TestCase):
    def test_inclusive_and_ties(self):
        self.assertEqual(_cutoff(1, F(3, 4), F(1, 4)), 0)
        self.assertEqual(_cutoff(100, F(1, 10), F(1, 20)), 4)
        self.assertEqual(_cutoff(5, F(49, 100), F(1, 40)), -1)
        out = calibrate(2, (1, 2), ((0, 1),), (1,)*4+(2,)*96, risk=F(1, 10))
        self.assertEqual((out.lengths, out.ambiguous_rows), ((1,), 4))
        out = calibrate(2, (1, 2), ((0, 1),), (1,)*5+(2,)*95, risk=F(1, 10))
        self.assertEqual(out.omitted, 0)

    def test_onset(self):
        self.assertEqual([_onset(x, (1, 2), ((0,), (1,)), 3)
                          for x in (3, 1, 0)], [2, 1, 1])
        self.assertEqual(_onset(0, (1, 2), ((0, 1),), 3), 2)
        self.assertEqual(_onset(0, (1, 2, 3), ((0, 1, 2),), 3), 3)

    def test_short_and_constant(self):
        for edges in ((), (0, 3)):
            out = calibrate(2, edges, ((), (1,), (0,)), (0,), risk=F(1, 5))
            self.assertEqual((out.order_index, out.lengths), (1, (0, 1, 1)))
        out = calibrate(2, (1,), ((1, 0),), (0,), risk=F(1, 5))
        self.assertEqual((out.cutoff, out.omitted), (-1, 0))

    def test_pilot_and_outcomes(self):
        self.assertEqual(pilot_order(3, 5, (1, 2, 0)), (2, 0))
        self.assertIs(resolve(3, (3, 6), 4, 3), True)
        self.assertIs(resolve(3, (3, 6), 4, 1), False)
        self.assertIsNone(resolve(3, (3, 6), 4, 2))
        with self.assertRaises(ValueError):
            resolve(3, (3, 6), 4, 6)

    def test_guards(self):
        with self.assertRaises(ValueError):
            pilot_order(2, 1, (0,))
        for bad in (((1, 1),), ((True,),), ((2,),), ([-1],), ()):
            with self.assertRaises(ValueError):
                calibrate(2, (1,), bad, (0,), risk=F(1, 2))
        with self.assertRaisesRegex(ValueError, "incidence"):
            calibrate(4096, ((1 << 4096)-1,), ((0,),), (0,)*1000, risk=F(1, 2))
