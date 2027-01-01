import unittest

from git_replay import Index
from guards import Leaf
from subsidy import Subsidy, designated, waves


class Sharing(unittest.TestCase):
    def test_cost(self):
        self.assertEqual(designated([(3, 2), (6, 6)]), 3)
        self.assertEqual(designated([(3, 2), (6, 6)], 1), 2)
        self.assertIsNone(waves([(3, 2), (6, 6)]))
        self.assertEqual(waves([(2, 2), (3, 2), (8, 8)], 1), ((2,), (1, 0)))
        self.assertEqual(waves([]), ())

    def test_join(self):
        plan = Subsidy([b'a/x', b'a/b/y', b'c/z'], {})
        for p in (b'a', b'a/x', b'a/b', b'a/b/z', b'c/z/q', b'd'):
            i = Index()
            i.change(p, Leaf(0o100755, b'o'))
            i.work.clear()
            self.assertEqual(plan.execute(i), p in (b'a/b/z', b'd'))
            self.assertLessEqual(sum(i.work.values()), plan.worst)
        self.assertEqual(plan.validate(Index()), (True, ((0,), (1,))))
        self.assertEqual(plan.validate(Index(), 1), (True, ((0, 1),)))
