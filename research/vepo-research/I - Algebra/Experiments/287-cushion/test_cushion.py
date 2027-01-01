import unittest

from cushion import compile_forest, verify
from git_replay import Index
from guards import Leaf


class Sharing(unittest.TestCase):
    def test_broom(self):
        t, = compile_forest([b'a/b/c/d', b'a/x', b'a/y'])
        self.assertTrue(t.tight)
        self.assertEqual((t.worst, t.empty), (5, 5))
        with self.assertRaises(ValueError):
            compile_forest([b'a', b'a/x'])

    def test_mix(self):
        forest = compile_forest([b'a/b/c', b'a/x', b'a/y'])
        self.assertEqual((forest[0].worst, forest[0].empty), (5, 1))
        for p in (b'a', b'a/b', b'a/y/z', b'a/b/d'):
            index = Index()
            index.change(p, Leaf(0o100644, b'x'))
            index.work.clear()
            self.assertEqual(verify(index, forest), p == b'a/b/d')
            self.assertLessEqual(sum(index.work.values()), 5)
