import unittest

from bulk import Bulk
from git_replay import Index
from guards import Leaf


class Fusion(unittest.TestCase):
    x = Leaf(0o100644, b'x')

    def test_conflicts_even_when_erased(self):
        plan = Bulk.compile({(-1, 0): [(b'a/b', None, self.x)],
                             (0, 1): [(b'a/b', self.x, None)]})
        for key in (b'a', b'a/b', b'a/b/b', b'a/c'):
            index = Index()
            index.change(key, self.x)
            self.assertEqual(plan.execute(index), key == b'a/c')
            self.assertEqual(index.files, {key: self.x})

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Bulk([b'a', b'a/b'], {})
        with self.assertRaises(ValueError):
            Bulk([b'a'], {b'b': self.x})
        with self.assertRaises(ValueError):
            Bulk.compile({(-1, 0): [(b'a', None, self.x)],
                          (0, 1): [(b'a', self.x, None)], (-1, 1): []})
        self.assertTrue(Bulk.compile({}).execute(Index()))

    def test_counts(self):
        data = dict.fromkeys([b'a/b', b'a/c', b'd'], self.x)
        plan = Bulk(data, data)
        for adaptive in (True, False):
            index = Index()
            self.assertTrue(plan.execute(index, adaptive=adaptive))
            self.assertEqual(index.files, data)
            self.assertEqual(index.counts[b'a'], 2)
            self.assertEqual(sum(index.work.values()), 9 if adaptive else 11)
