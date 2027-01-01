"""Exact repeated-name equivalence and minimum-change witnesses."""

import unittest

from linked import linked_difference


class LinkedTests(unittest.TestCase):
    def test_fixed(self):
        self.assertEqual(linked_difference([('abc',)], []), {})
        self.assertIsNone(linked_difference([('abc',)], [('a',), ('bc',)]))

    def test_shared(self):
        p = [('x', 'new', ''), ('y', 'a', 'b'), ('x', '', 'old')]
        q = [('x', 'new', ''), ('y', 'a', ''), ('y', '', 'b'), ('x', '', 'old')]
        self.assertIsNone(linked_difference(p, q))
        self.assertIsNone(linked_difference(p, q, nearest=True))

    def test_unused(self):
        p = [(None, 'a', 'a'), ('', '', '')]
        self.assertIsNone(linked_difference(p, [('a',)]))
        self.assertEqual(linked_difference(p, [], nearest=True), {None: 0, '': 0})

    def test_third_order(self):
        w = [(1, 'b', ''), (2, '', 'a'), (1, '', 'b'), (2, 'a', '')]
        p = [('ba',)] + w
        q = [(0, 'ba', '')] + w + [(0, '', 'ba')]
        for nearest in (False, True):
            self.assertEqual(linked_difference(p, q, nearest=nearest), {0: 1, 1: 1, 2: 1})

    def test_nearest(self):
        p = [('x', '', 'a'), ('y', '', 'b'), ('z', '', 'c')]
        q = [('y', '', 'b'), ('x', '', 'a')]
        self.assertEqual(linked_difference(p, q, nearest=True), {'x': 0, 'y': 0, 'z': 1})

    def test_bad_stage(self):
        with self.assertRaises(ValueError):
            linked_difference([('x', 'y')], [])
