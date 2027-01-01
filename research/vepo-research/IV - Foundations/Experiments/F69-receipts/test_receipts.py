from fractions import Fraction as Q
from random import Random
import unittest

from receipts import Band, ordered, schedule, teams


class ReceiptTests(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(schedule(2, 5), ())
        self.assertEqual(schedule(17, 1), (15,))
        self.assertEqual(schedule(17, 2), (3, 3))
        self.assertEqual(schedule(17, 100), (1, 1, 1, 1))

    def test_exact(self):
        for sign in (-1, 1):
            def metric(mask):
                return 10 + mask.bit_count() + sign * ((mask & 0b10001) == 0b10001)

            out = ordered(10, [11]*12, 22 + sign, lambda batch: map(metric, batch),
                          waves=2, widths=[0]*10)
            self.assertEqual(out.slack, 1)
            self.assertEqual(out.witness.effect, Band(sign, sign))
            self.assertEqual(out.witness.right, 16)
            self.assertLessEqual(len(out.batches), 2)
            self.assertLessEqual(sum(map(len, out.batches)), 5)

    def test_threshold(self):
        def read(batch):
            return [Band(x.bit_count()-2, x.bit_count()-1) for x in batch]

        out = ordered(0, [0]*5, 3, read, waves=2, widths=[1]*3)
        self.assertEqual(out.slack, 0)
        self.assertIsNone(out.witness)
        out = ordered(0, [0]*5, Q(10, 3), read, waves=2, widths=[1]*3)
        self.assertEqual(out.slack, Q(1, 3))
        self.assertEqual(out.witness.effect.lo, Q(1, 3))

    def test_team_and_reuse(self):
        def read(batch):
            return [int(mask & 3 == 3) for mask in batch]

        out = teams(0, [0]*5, 1, read, Random(69).randrange, trials=128)
        self.assertEqual(out.witness.effect, Band(1, 1))
        self.assertEqual(len(out.batches), 1)
        self.assertEqual(len(out.readings), len(set(dict(out.readings))))
        out = ordered(4, [2, 7], 6, None, waves=1)
        self.assertFalse(out.batches)
        self.assertEqual(out.witness.effect, Band(1, 1))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            ordered(0, [1, 2, 3], 9, lambda b: [], waves=1)
        with self.assertRaises(ValueError):
            ordered(0, [1, 2, 3], 9, lambda b: [Band(0, 2)], waves=1, widths=[1])
        with self.assertRaises(ValueError):
            ordered(0.0, [0, 0], 0, None, waves=1)
        with self.assertRaises(ValueError):
            teams(0, [0, 0], 1, None, lambda n: n, trials=1)
        with self.assertRaises(ValueError):
            Band(1, 0)


if __name__ == "__main__":
    unittest.main()
