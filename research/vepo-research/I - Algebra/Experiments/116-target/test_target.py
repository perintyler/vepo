"""Inverse compilation of exact file targets."""

import unittest

from choose import cheapest
from target import compile_target


class TargetTests(unittest.TestCase):
    def test_conflicting_repeats(self):
        p = [('x', '', 'a'), ('x', '', 'b')]
        self.assertIsNone(compile_target(p, 'a', {'x': 1}))
        self.assertEqual(compile_target(p, 'ab', {'x': 1}).width, 1)

    def test_tie(self):
        p = [(k, '', 'a') for k in range(5)]
        costs = {i: v for i, v in enumerate([4, 1, 1, -1, 2])}
        z = compile_target(p, 'aa', costs)
        self.assertEqual((z.count, z.minimum_count, z.price, z.enabled),
                         (10, 2, 0, {1, 3}))
        probes = cheapest([(1, 0, 1)], [(1,)], z.choices, z.minimum_root, costs)
        self.assertEqual(probes[-1], (0, {2, 3}))

    def test_width(self):
        def make(p):
            return compile_target([(i, '', '') for i in p], '', dict.fromkeys(p, 0))
        self.assertEqual(make('abccba').width, 1)
        self.assertEqual(make('abcabc').width, 3)
        self.assertEqual(make('abdacdbc').width, 3)
        self.assertEqual(make('aaaa').count, 2)
        with self.assertRaises(OverflowError):
            compile_target([(i, '', '') for i in 'abab'], '', {'a': 0, 'b': 0}, max_width=1)

    def test_empty(self):
        self.assertEqual(compile_target([], '', {}).count, 1)
        self.assertIsNone(compile_target([], 'a', {}))
        with self.assertRaises(ValueError):
            compile_target([], '', {0: 0})

    def test_nested(self):
        p = [(i, '', 'a') for i in [*range(12), *reversed(range(12))]]
        z = compile_target(p, 'a'*12, dict.fromkeys(range(12), 0))
        self.assertEqual(z.minimum_count, 924)
