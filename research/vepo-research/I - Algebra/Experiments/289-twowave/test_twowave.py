import unittest

from git_replay import Index
from guards import Leaf
from locate import capacity
from twowave import TwoWave, policies


class Batches(unittest.TestCase):
    def test_chains(self):
        for n in range(1, 24):
            path = b'/'.join([b'x']*n)
            front = policies([path])
            for w in range(front[0].worst, n+2):
                e = min(x.empty for x in front if x.worst <= w)
                self.assertEqual(e, next(k for k in range(1, w+1) if capacity(w, 2, k) >= n))

    def test_host(self):
        self.assertEqual(policies([])[0].worst, 0)
        with self.assertRaises(ValueError):
            policies([b'a', b'a/b'])
        p = TwoWave([b'a/b/c/d/x', b'a/b/c/d/y/z'], {})
        for key in (b'a/b', b'a/c', b'a/b/c/d/y/z/z', b'a/b/c/d/y/a'):
            for j, row in enumerate(p.front):
                idx = Index()
                idx.change(key, Leaf(0o120000, b'o'))
                idx.work.clear()
                good, sizes = p.validate(idx, j)
                self.assertEqual(good, key in (b'a/c', b'a/b/c/d/y/a'))
                self.assertEqual(sum(sizes), sum(idx.work.values()))
                self.assertLessEqual(sum(sizes), row.worst)
