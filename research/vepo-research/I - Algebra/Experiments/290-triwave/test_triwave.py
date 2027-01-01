import unittest

from git_replay import Index
from guards import Leaf
from triwave import TriWave, singleton


class Three(unittest.TestCase):
    def test_partition(self):
        s = singleton({b'a', b'a/x', b'a/x/y', b'a/x/z', b'a/b'})
        self.assertEqual(s.worst, 4)
        self.assertEqual(s.cuts, (b'a/x',))
        with self.assertRaises(ValueError):
            singleton({b'a'})

    def test_joint(self):
        p = TriWave([b'a/b/c', b'a/y', b'a/x', b'b/y'], {})
        self.assertTrue(p.joint)
        for key in (b'a', b'a/b', b'a/b/z', b'b/x', b'b/y/sub', b'c'):
            for mode in (True, False):
                idx = Index()
                idx.change(key, Leaf(0o100644, b'x'))
                idx.work.clear()
                ok, sizes = p.validate(idx, mode)
                self.assertEqual(ok, key in (b'a/b/z', b'b/x', b'c'))
                self.assertEqual(sum(sizes), sum(idx.work.values()))
                self.assertLessEqual(len(sizes), 3 + mode)
                self.assertLessEqual(sum(sizes), p.worst)
