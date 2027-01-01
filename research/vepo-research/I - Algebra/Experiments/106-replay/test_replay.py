import unittest

from replay import Replay, farthest


class ReplayTests(unittest.TestCase):
    def test_bypass(self):
        seq = [(1,), (2,), (1,)]
        plan = farthest([0]*3, [(0,), (1,), (2,)], [False, True, True], seq)
        self.assertEqual(plan, [(), (), (2,), ()])

    def test_flush(self):
        h = [(i,) for i in range(9)]
        s = Replay([0]*9, h, [False]*4+[True]*5)
        s.start()
        for e in h[4:]:
            q = s.step(e)
        self.assertEqual(len(q), 1)
        self.assertEqual(s.work['marked'], 5)
        self.assertLessEqual(len(s.step((0,))), 2)

    def test_rank_counterexample(self):
        r = [0, 0, 1, 1, 1]
        h = [(0, 2), (0, 4), (0,), (1,), (3,)]
        s = [False, None, None, False, True]
        self.assertEqual(farthest(r, h, s, [(0,), (1,)]), [(2,), (0, 1), (1,)])

    def test_guards(self):
        a = Replay([0, 1], [(0, 1)])
        with self.assertRaises(ValueError):
            a.step((0, 1))
        self.assertEqual(a.start(), (0, 1))
        with self.assertRaises(ValueError):
            a.step((0,))
        with self.assertRaises(ValueError):
            a.start()
