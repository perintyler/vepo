"""Check exact, probabilistic and deliberately singular settings."""

from fractions import Fraction
import unittest
from unittest.mock import patch

from flat import flat_suite, _PRIME


class FlatTests(unittest.TestCase):
    def test_shape(self):
        self.assertEqual(flat_suite([(0, 1, 2)], [(1, 1, 2)]).settings, ({0},))
        self.assertEqual(flat_suite([], [(1,)]).settings, (set(),))
        for bad in [(False,), (0, -1, 1), (1, 2)]:
            with self.assertRaises(ValueError):
                flat_suite([bad], [])

    def test_bad_point(self):
        # Swapping optional distinct letters changes only the joint setting.
        a = [('x', 0, 1), ('y', 0, 1)]
        self.assertEqual(len(flat_suite(a, reversed(a)).settings), 4)
        with patch('flat.randbelow', return_value=1):
            trial = flat_suite(a, reversed(a), randomize=True)
        self.assertNotIn(frozenset('xy'), trial.settings)
        self.assertEqual(trial.failure_bound, Fraction(2, _PRIME))

    def test_full_rank(self):
        a = [(1, 0, 1), (2, 0, 5)]
        with patch('flat.randbelow', return_value=4):
            trial = flat_suite(a, a, randomize=True)
        self.assertEqual(len(trial.settings), 3)
        self.assertEqual(trial.failure_bound, 0)

    def test_linked(self):
        w = [('y', 1, 0), ('z', 0, 1), ('y', 0, 1), ('z', 1, 0)]
        a = [(2,)] + w
        b = [('x', 2, 0)] + w + [('x', 0, 2)]
        self.assertIn(frozenset('xyz'), flat_suite(a, b).settings)

    def test_zero(self):
        a = [(None, 1, 0), ('x', 0, 1)]
        with patch('flat.randbelow', return_value=0):
            trial = flat_suite(a, reversed(a), randomize=True)
        self.assertEqual(trial.point, 0)
        self.assertEqual(len(trial.settings), 4)

    def test_budget(self):
        d = 1 << 1000
        a = [(d,), (None, 0, d), (None, 1, d)]
        self.assertEqual(len(flat_suite(a, a, max_shift=0).settings), 2)
        a.append((1, 0, 1))
        self.assertEqual(len(flat_suite(a, a, max_shift=1).settings), 3)
        a.append((2, 0, 1))
        with self.assertRaises(OverflowError):
            flat_suite(a, a)
        with self.assertRaises(OverflowError):
            flat_suite(a, a, randomize=True)
