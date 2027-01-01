"""Branch identity under exact output-preserving program edits."""

import unittest

from branch_map import branch_map
from frame import frame_binary


class BranchTests(unittest.TestCase):
    def test_group(self):
        p = branch_map([('', 'a'), ('aa', ''), ('a', ''), ('b', 'b')])
        self.assertTrue(p.accepts(p, [(2, 1), (1, 0), (0, 1), (3, 1)]))
        self.assertFalse(p.accepts(p, [(2, 0), (1, 0), (0, 0), (3, 0)]))
        self.assertFalse(p.accepts(p, [(1, 1), (0, 1), (2, 0), (3, 0)]))

    def test_barriers(self):
        for plan in [[('a', 'b')] * 2, [('', 'a'), ('b',), ('', 'a')]]:
            p = branch_map(plan)
            self.assertFalse(p.accepts(p, [(1, 0), (0, 0)]))

    def test_distinct(self):
        self.assertIsNone(branch_map([('x',)]).transport(branch_map([('y',)])))
        self.assertEqual(branch_map([]).transport(branch_map([('',)])), ())

    def test_shift(self):
        p = branch_map([('', 'ab'), ('a',), ('ua', 'ub')])
        q = branch_map([('aba', 'a'), ('u',), ('b', 'a')])
        self.assertEqual(p.transport(q), ((0, 1), (1, 1)))

    def test_reframe(self):
        plan = [('aa', ''), ('a', ''), ('ab',), ('b', 'c'), ('b', 'b')]
        p, q = map(branch_map, (plan, frame_binary(plan, 7)))
        self.assertTrue(p.accepts(q, p.transport(q)))

    def test_invalid(self):
        p = branch_map([('a', 'b'), ('b', 'a')])
        for m in [[], [(0, 0)], [(0, 0), (0, 1)], [(0, 2), (1, 0)], [(0, 0), (2, 0)]]:
            self.assertFalse(p.accepts(p, m))
