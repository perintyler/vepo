"""Output-sensitive change reporting."""

import unittest
from itertools import combinations

from switch import Switch, orient
from undo import History


class SwitchTests(unittest.TestCase):
    def test_parallel(self):
        s = Switch(History(2, [(0, 1), (0, 1), (0, None), (None, 1)]))
        self.assertEqual(dict(s.flip(1)), {0: True, 1: True, 3: True})
        self.assertEqual(dict(s.flip(0)), {0: False, 1: False, 2: False})
        self.assertEqual(dict(s.flip(1)), {3: False})
        self.assertEqual(dict(s.flip(0)), {2: True})

    def test_dense(self):
        z = orient(10, combinations(range(10), 2))
        self.assertEqual(z.limit, 5)
        self.assertGreater(len(z.dense), 8)

    def test_sparse(self):
        s = Switch(History(100, [(0, i) for i in range(1, 100)]))
        self.assertEqual(s.flip(0), [])
        self.assertLessEqual(s.work['push'], 1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            orient(2, [(0, 1), (0, 1)])
        with self.assertRaises(ValueError):
            Switch(History(1, [])).flip(-1)
