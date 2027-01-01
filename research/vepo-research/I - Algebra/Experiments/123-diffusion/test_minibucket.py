"""Split-bucket exact recovery and tied optima."""

from dataclasses import replace
import unittest

from minibucket import optimize
from undo import History
from waves import schedule


class SparseTests(unittest.TestCase):
    def test_triangle(self):
        z = schedule(History(3, [(0, 1), (1, 2), (0, 2)]), range(3), [])
        r = optimize(z, 2, arity=2)
        self.assertEqual((r.worst, r.count, r.volume), (2, 2, 2))
        self.assertTrue(r.core)
        self.assertEqual(r, optimize(z, 2, arity=2))
        self.assertNotEqual(r, replace(r, survivors=()))

    def test_no_split(self):
        z = schedule(History(2, [(0, 1)]), [], [0, 1])
        r = optimize(z, 3)
        self.assertEqual((r.count, r.volume, r.menus), (3, 2, 2))
        self.assertEqual(r.survivors, ((),))

    def test_empty(self):
        z = schedule(History(0, []), [], [])
        self.assertEqual(optimize(z, 2).count, 1)

    def test_limits(self):
        z = schedule(History(3, []), range(3), [])
        with self.assertRaises(OverflowError):
            optimize(z, 3, limit=10)
        with self.assertRaises(ValueError):
            optimize(z, 3, arity=1)
