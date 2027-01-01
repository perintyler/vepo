"""Prefix-preserving verification paths under point and batch updates."""

import unittest
from collections import Counter

from choose import Choices
from surgery import compile_index


class UpdateTests(unittest.TestCase):
    def test_two_probes(self):
        # Storage A,B,C in the two decision settings yields A=B then A=C.
        g = Choices()
        root = g.weight(['x'], 0, 1)
        z = compile_index([(1,)], [('x', 1, 1)], g, root, {'x': 1})
        for v, t, answer in [('d', 'a', (0, set())), ('d', 'd', (1, {'x'})),
                             ('c', 'c', None)]:
            w = Counter()
            m = z.monitor('abc', work=w)
            self.assertEqual(m.replace(0, v), (0, set()))
            self.assertEqual(m.replace(1, t), answer)
            self.assertLessEqual(w['comparisons'], 6)

    def test_alias(self):
        g = Choices()
        root = g.weight([0], 0, 1)
        z = compile_index([(1,)], [(0, 1, 1)], g, root, {0: 0}, storage=[0, 0, 1])
        m = z.monitor([2, 2])
        self.assertEqual(m.replace(1, 3), (0, {0}))
        self.assertIsNone(m.batch([(1, 7), (0, 9), (0, 7)]))
        with self.assertRaises(IndexError):
            m.batch([(1, 2), (2, 7)])
        self.assertIsNone(m.earliest())

    def test_length(self):
        g = Choices()
        root = g.weight(['a'], 0, 1)
        z = compile_index([(1,)], [('a', 1, 0)], g, root, {'a': 2})
        m = z.monitor('ab')
        self.assertEqual(m.earliest(), (0, set()))
        self.assertEqual(m.replace(0, 'b'), (2, {'a'}))

    def test_empty(self):
        g = Choices()
        root = g.leaf([])
        z = compile_index([], [], g, root, {})
        self.assertIsNone(z.monitor([]).earliest())
        self.assertEqual(compile_index([(1,)], [], g, root, {}).monitor([0]).earliest(),
                         (0, set()))

    def test_invalid(self):
        g = Choices()
        root = g.leaf([])
        with self.assertRaises(ValueError):
            compile_index([], [(1,)], g, root, {}, storage=[1])
        with self.assertRaises(ValueError):
            compile_index([], [], g, root, {}).monitor([0])
