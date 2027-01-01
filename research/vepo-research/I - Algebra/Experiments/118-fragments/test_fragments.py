"""Read-once specialization under independent undo."""

import unittest

from fragments import compile_fragments, Frontier
from undo import History


class FragmentTests(unittest.TestCase):
    def test_exclusion(self):
        h = History(2, [(0, 1), (1, None), (0, 1)])
        z = compile_fragments(h, [0, 1])
        self.assertEqual(len(z.fragments), 2)
        self.assertEqual(z.visible({1}), (0, 2))
        self.assertEqual(z.visible(), (1,))

    def test_blocked(self):
        h = History(2, [(0, None), (1, None), (0, None)])
        self.assertEqual(len(compile_fragments(h, [0, 1]).fragments), 3)
        self.assertEqual(len(compile_fragments(h, []).fragments), 1)

    def test_four_winners(self):
        f = Frontier()
        f.push(10, 11, 4)
        for i, (a, b) in reversed(list(enumerate([(1, 3), (2, 3), (4, 6), (5, 7)]))):
            f.push(a, b, i)
        for i, (a, b) in enumerate([(-1, -2), (-1, 1), (3, -2), (3, 4)]):
            self.assertEqual(f.latest(a, b)[2], i)
        self.assertEqual(len(f.records), 4)

    def test_hidden(self):
        h = History(2, [(None, 1), (0, 1)])
        z = compile_fragments(h, [0])
        self.assertEqual(z.fragments, ())
        with self.assertRaises(ValueError):
            z.visible({1})
