"""Named read-once recognition, optimization and diagnostic cases."""

import unittest

from linked import linked_difference
from once import compile_once


class OnceTests(unittest.TestCase):
    def test_single(self):
        p = [(0, 'aa', 'b'), ('a',), (0, 'x', '')]
        q = compile_once(p, 5)
        self.assertEqual(q.reason, 'ok')
        self.assertEqual(len(q.plan), 1)
        self.assertIsNone(linked_difference(p, q.plan))

    def test_hidden_cycle(self):
        p = [(0, 'a', ''), (1, 'b', ''), (2, 'a', ''), (0, 'b', '')]
        self.assertEqual(compile_once(p).reason, 'cycle')

    def test_overlap(self):
        p = [(0, 'a', ''), (1, 'b', ''), (0, 'a', '')]
        self.assertEqual(compile_once(p).reason, 'pair')

    def test_dependent(self):
        p = [(0, 'a', ''), (1, 'b', ''), (0, '', 'a')]
        self.assertEqual(compile_once(p).reason, 'interaction')

    def test_deletion(self):
        p = [(None, 'a', ''), ('v', 'aa', ''), (None, '', 'a')]
        q = compile_once(p, 4)
        self.assertEqual(len(q.plan), 1)
        self.assertEqual(q.plan[0][0], 'v')
        self.assertIsNone(linked_difference(p, q.plan))

    def test_coincident(self):
        p = [(1, '', 'a'), (0, '', 'aa'), ('xy',)]
        q = compile_once(p, 2)
        self.assertIsNone(linked_difference(p, q.plan))

    def test_empty(self):
        self.assertEqual(compile_once([]).plan, ())
        with self.assertRaises(ValueError):
            compile_once([('a', 'b')])
