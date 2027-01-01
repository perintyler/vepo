"""Tests for explicit multi-price menus."""

import unittest

from surgery import Index
from three import comparisons, compile_menu


class MenuTests(unittest.TestCase):
    def test_tie_trap(self):
        def chain(first):
            return Index(3, (0, 1), ((first, 2, 0), (0, 1, 1)), None)
        left, right = chain(0), chain(1)
        self.assertEqual(len(comparisons([left, right])), 2)
        self.assertEqual(len(comparisons([left, right], greedy=True)), 3)

    def test_common_prefix(self):
        def order(i, j):
            return Index(4, (0, 1), ((0, 1, 0), (i, j, 1)), None)
        graph = comparisons([order(1, 2), order(0, 2), order(1, 3)])
        self.assertEqual(len(graph), 3)
        self.assertEqual(graph[0], (0, 1, (0, 0, 0)))

    def test_triangle(self):
        groups = [{0}, {1, 'x'}, {2, 'y'}]
        plan = [(i, 0, 1) for i in range(3)]
        menu = compile_menu(plan, plan, groups, dict.fromkeys([0, 1, 2, 'x', 'y'], 0),
                            ['x', 'y'], storage=[0, 1, 2, 1, 2, 0])
        self.assertEqual(len(menu.probes), 3)
        failed = menu.evaluate(lambda i, j: i == j)
        for x, y, k in [(0, 0, 0), (-5, -5, 1), (8, -1, 2)]:
            self.assertEqual(menu.lookup(failed, {'x': x, 'y': y}),
                             (min(0, x, y), groups[k]))

    def test_fallback(self):
        menu = compile_menu([(1,)], [('x', 0, 1)], [(), ('x',)], {'x': 0}, {'x'})
        failed = menu.evaluate(lambda i, j: True)
        self.assertEqual(menu.lookup(failed, {'x': -20}), (0, set()))
        with self.assertRaises(ValueError):
            menu.lookup(failed, {})

    def test_empty(self):
        menu = compile_menu([], [], [], {}, [])
        self.assertEqual(menu.probes, ())
        self.assertIsNone(menu.lookup(menu.evaluate(self.fail), {}))
