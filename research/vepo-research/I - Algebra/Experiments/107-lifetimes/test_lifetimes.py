import unittest

from lifetimes import History, cover


class LifetimeTests(unittest.TestCase):
    def test_strict(self):
        hist = History([0, 0, 1, 1, 1], [(0, 2), (0, 4), (0,), (1,), (3,)],
                       [False, None, None, False, True], [(0,), (1,)])
        self.assertEqual(hist.optimum(), [(1,), (0,), (1,)])
        with self.assertRaises(ValueError):
            hist.realize(0)

    def test_fractional_gap(self):
        # High jobs spanning, start-only, end-only. Two overlapping low jobs.
        jobs = [(1, 1, 3), (1, 1, 1), (1, 3, 3), (0, 1, 2), (0, 2, 3)]
        trace = []
        for t in (1, 2, 3):
            trace.extend((i,) for i, (_, a, _) in enumerate(jobs) if a == t)
            trace.extend((i,) for i, (_, _, b) in enumerate(jobs) if b == t)
        trace.extend([(5,), (6,)])
        h = History([v for v, _, _ in jobs]+[0, 1], [(i,) for i in range(7)],
                    [True]*5+[False]*2, trace)
        self.assertEqual(len(h.ids), 12)
        self.assertEqual(sum(map(len, h.optimum())), 9)
        halves = [1, 2, 2, 1, 1]
        for t in (1, 2, 3):
            for p in (0, 1):
                self.assertLessEqual(sum(k for k, (v, a, b) in zip(halves, jobs)
                                         if v <= p and a <= t <= b), 2*(p+1))

    def test_multicover(self):
        self.assertEqual(cover([(7, 2), (6, 2)]), 6)
        self.assertEqual(cover([]), 0)
        with self.assertRaises(OverflowError):
            cover([(3, 1)], limit=1)
        with self.assertRaises(ValueError):
            cover([(1, 2)])

    def test_empty(self):
        self.assertEqual(History([], [], None, [()]).optimum(), [(), ()])
        with self.assertRaises(ValueError):
            History([0], [], [False], [(0,)])
