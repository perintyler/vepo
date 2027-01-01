import unittest
from guards import Leaf, Plan, put
from library import box, nested

A, B = Leaf(7, b'a'), Leaf(7, b'b')


class Libraries(unittest.TestCase):
    def test_revert(self):
        target = put(b'x', B, A)
        seq = [Plan(), target, put(b'x', A, A)]
        z = nested(seq, target)
        self.assertEqual(z.tags, (0, 1, 1))
        self.assertEqual(z.witnesses, (0, 1))
        self.assertFalse(box(seq[0], target).conflicts(box(seq[2], target)))

    def test_early_check(self):
        target = put(b'x', B, A)
        z = nested([Plan(), put(b'x', A, A), target], target)
        self.assertEqual(z.intervals, ((0, 0), (0, 1), (1, 2)))
        self.assertEqual(len(z.repairs), 2)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            nested([put(b'x', A, B)], put(b'x', B, A))
