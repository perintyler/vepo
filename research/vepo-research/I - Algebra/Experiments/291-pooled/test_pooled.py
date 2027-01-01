import unittest

from git_replay import Index
from pooled import Pooled, profiles, join, project


class Pooling(unittest.TestCase):
    def test_table(self):
        f = profiles([(True, 0), (False, 1)], 2)
        self.assertEqual(project(join(f, f)), ((2, 2),))
        self.assertEqual(profiles([(True, 0), (False, 0)], 2), ())
        with self.assertRaises(ValueError):
            profiles([(False, 0)], 1)

    def test_trivial(self):
        p = Pooled([b'a/b/c', b'a/y', b'a/x', b'b/y'], {})
        self.assertEqual(p.frontier, ((7, 2),))
        self.assertEqual(p.validate(Index()), (True, (1, 1)))
