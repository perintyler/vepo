import unittest

from conditional import frontier, predict
from opspan import Label


class Simulation(unittest.TestCase):
    def test_empty_job(self):
        s = Label(0, 0, 2, {}, ())
        r, h = predict(0, s, {0: 1}, [(0, 1)], [()], {(0, 1): 9}, {0: 0})
        self.assertEqual((r, h), ({0: 0}, 9))

    def test_merge(self):
        ps = [(-1,), (-1,), (0, 1), (2,)]
        m = {(-1, 0): 1, (-1, 1): 2, (0, 2): 2, (1, 2): 1, (2, 3): 3}
        w = dict(zip(m, [8, 9, 3, 1, 4]))
        f, stats = frontier(ps, m, w, 3)
        self.assertEqual([(s.work, s.span) for s in f], [(14, 13), (15, 12)])

    def test_trivial(self):
        self.assertEqual(frontier([], {}, {}, 0)[0][0].work, 0)

    def test_paths(self):
        ps = [(-1,), (-1, 0)]
        m = {(-1, 0): 1, (-1, 1): 2, (0, 1): 2}
        for path in [(), (0,), (1,), (0, 0, 1), (-1, 0, 1), (2,)]:
            with self.assertRaises(ValueError):
                frontier(ps, m, m, 3, incumbents=[path])
        f, _ = frontier(ps, m, m, 3, incumbents=[(0, 1)])
        self.assertEqual([(s.work, s.span) for s in f], [(3, 2)])
