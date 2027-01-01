import unittest

from enrich import compatible, encode, extend, maximal
from floors import starts


def stages(n):
    ps = [(-1,)]
    m = {(-1, 0): 3}
    w = {(-1, 0): 0}
    for i in range(n):
        a = i*4
        ps.extend([(a,), (a, a+1), (a+1, a+2), (a+3,)])
        for u, v, mask, cost in [(0,1,1,1), (0,2,0,0), (1,2,0,0),
                                 (1,3,0,0), (2,3,2,1), (3,4,3,0)]:
            m[a+u,a+v] = mask
            w[a+u,a+v] = cost
    return ps, m, w


class Strongest(unittest.TestCase):
    def test_gap(self):
        for n in range(1, 6):
            ps, m, w = stages(n)
            jobs, adj = compatible(ps, m)
            top = encode(jobs, maximal(adj, limit=20000))
            lo = starts(jobs, top, w)
            self.assertEqual(max(lo[i]+w[e] for i, e in enumerate(jobs)), 1)

    def test_cap(self):
        with self.assertRaises(OverflowError):
            maximal([0, 0], limit=1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            extend([0, 1], [0, 0], {0: 1, 1: 1})
