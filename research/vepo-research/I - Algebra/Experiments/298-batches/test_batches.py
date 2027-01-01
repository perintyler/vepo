import unittest

from batches import Batches, Schedule
from git_replay import Index
from guards import Leaf


class Validation(unittest.TestCase):
    def test_foreign(self):
        t = Batches([b'a/b', b'a/c'], Schedule((), (b'a',)), (3,4,1,1))
        self.assertEqual(t.validate(Index()), (True, (0,1,0)))
        self.assertEqual(t.validate(Index(), True), (True, (0,0,3)))
        with self.assertRaises(ValueError):
            t.run(lambda q: ())
        with self.assertRaises(ValueError):
            t.run(lambda q: [False])

    def test_nested(self):
        t = Batches([b'a/b/c', b'a/d', b'e/f'],
                    Schedule((b'a', b'a/b'), (b'e',)))
        for p in (b'a', b'a/b', b'a/d', b'a/b/x', b'a/q', b'e'):
            i = Index()
            i.change(p, Leaf(0o100755, b'x'))
            self.assertEqual(t.validate(i)[0], p in (b'a/b/x', b'a/q'))
        for bad in (Schedule((b'a',), (b'a/b',)), Schedule((b'a',), (b'a',)),
                    Schedule((), (b'a/b/c',))):
            with self.assertRaises(ValueError):
                Batches(t.names, bad)
        with self.assertRaises(ValueError):
            Batches(t.names, Schedule((), ()), (1, 1, 1, 1))
