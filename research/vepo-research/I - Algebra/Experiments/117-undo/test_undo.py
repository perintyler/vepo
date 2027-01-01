"""Whole-job retention and minimal rollback repair."""

import unittest

from undo import History


class UndoTests(unittest.TestCase):
    def test_coordinated(self):
        h = History(2, [(0, 1)])
        self.assertEqual(h.retain(), set())
        self.assertEqual(h.retain([{0}, {1}]), {0, 1})
        self.assertEqual(h.retain([{0, 1}]), set())
        self.assertEqual(h.repair(set(), {1}), {0, 1})
        self.assertEqual(h.visible({0}), (0,))

    def test_transitive(self):
        h = History(4, [(None, 0), (1, 2), (2, 3)])
        self.assertEqual(h.core, {0})
        self.assertEqual(h.retain([{2}]), {0, 1, 2, 3})
        self.assertEqual(h.repair(h.core, {3}), {1, 2, 3})
        with self.assertRaises(ValueError):
            h.policy({0, 1})

    def test_joint_economy(self):
        h = History(3, [(0, 1), (0, 2)])
        x = h.optimize([1, 1, 1], [({1}, 2)])
        self.assertEqual(x.kept, set())
        y = h.optimize([1, 1, 1], [({1}, 2), ({2}, 2)])
        self.assertEqual((y.kept, y.net), ({0, 1, 2}, 1))
        self.assertEqual(y.granted, {0, 1})

    def test_tie(self):
        h = History(2, [(0, 1)])
        self.assertEqual(h.optimize([1, 1], [({1}, 2)]).kept, set())

    def test_invalid(self):
        with self.assertRaises(ValueError):
            History(1, [(0, 0)])
        with self.assertRaises(ValueError):
            History(1, []).optimize([-1], [])
