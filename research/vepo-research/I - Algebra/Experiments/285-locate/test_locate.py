import unittest

from git_replay import Index
from guards import Leaf
from locate import capacity, locate


class Search(unittest.TestCase):
    def test_depth(self):
        for q in range(1, 12):
            for e in range(q+1):
                expected = 2**(q-1) - (2**(q-e-1) if e < q else 0)
                self.assertEqual(capacity(q, q, e), expected)
                self.assertEqual(capacity(q, 1, e), e)
        self.assertEqual(capacity(7, 2, 7), 16)

    def test_search(self):
        p = b'a/b/c/d'
        for key in (b'a', b'a/b', b'a/b/c', p, p+b'/z', b'a/c', b'a/b/c/z'):
            i = Index()
            i.change(key, Leaf(0o100644, b'x'))
            good, sizes = locate(i, p, 3, 2, 3)
            self.assertEqual(good, key in (b'a/c', b'a/b/c/z'))
            self.assertLessEqual(sum(sizes), 3)
        self.assertEqual(locate(Index(), p, 4, 4, 1), (True, (1,)))
        with self.assertRaises(ValueError):
            locate(Index(), p, 3, 3, 2)
        with self.assertRaises(ValueError):
            capacity(2, 1, 3)
