"""Optimal phase menus and replay."""

import unittest
from dataclasses import replace

from eliminate import solve, verify
from undo import History
from waves import schedule


class ChoiceTests(unittest.TestCase):
    def test_independent_sets(self):
        # Source 0 and sink 4 anchor an oriented triangle with compensation.
        atoms = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 4)] + [(0, 4)]*7
        z = schedule(History(5, atoms), range(5), [])
        x = solve(z, 2)
        y = solve(z, 2, menus=True)
        self.assertEqual(x.count, 4)
        self.assertEqual((y.worst, y.volume, y.count), (x.worst, 2, 3))
        self.assertTrue(verify(z, 2, y, menus=True))
        self.assertFalse(verify(z, 2, replace(y, count=2), menus=True))

    def test_no_conflict(self):
        z = schedule(History(5, []), range(5), [])
        self.assertEqual(solve(z, 3, menus=True).volume, 3**5)
        self.assertEqual(solve(z, 3).count, 3**5)

    def test_reverse(self):
        z = schedule(History(2, [(0, 1)]), [], range(2))
        self.assertEqual(solve(z, 2, menus=True).allowed, ((0,), (1,)))
        self.assertEqual(solve(z, 3).count, 3)
        self.assertEqual(solve(z, 3, menus=True).count, 2)

    def test_limit(self):
        z = schedule(History(3, [(0, 1), (0, 2)]), [0], [])
        with self.assertRaises(OverflowError):
            solve(z, 30, menus=True)
