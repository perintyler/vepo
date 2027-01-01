import unittest

from pathtrace import solve, plan


class Route(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(plan([], {}, {}, 0)[0], [(0,0,())])
        self.assertEqual(plan([], {}, {}, 1)[0], [])

    def test_erased(self):
        ps = [(-1,), (-1,), (0,1), (2,)]
        m = {(-1,0):1, (-1,1):2, (0,2):2, (1,2):1, (2,3):0}
        w = dict(zip(m,[1,3,2,1,9]))
        self.assertEqual(plan(ps,m,w,3)[0], [(12,9,(0,2,3))])

    def test_frontier(self):
        ps = [(-1,), (-1,), (0,1), (2,)]
        m = {(-1,0):1, (-1,1):2, (0,2):2, (1,2):1, (2,3):3}
        w = dict(zip(m,[8,9,3,1,4]))
        self.assertEqual(solve(ps,m,w)[0], [(14,13,(1,2,3)), (15,12,(0,2,3))])
        with self.assertRaises(OverflowError):
            solve(ps,m,w,keys=0)
