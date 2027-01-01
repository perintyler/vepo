import unittest

from deadlines import compile_caps, frequency


class Counts(unittest.TestCase):
    def test_plateau(self):
        ps = [(-1,), (-1,), (0,1), (2,)]
        m = {(-1,0):1, (-1,1):2, (0,2):2, (1,2):1, (2,3):0}
        w = dict(zip(m,[1,3,3,1,9]))
        nodes,roots,_ = compile_caps(ps,m,w,[(13,9),(13,8),(12,9)])
        self.assertEqual([nodes[r][0] for r in roots], [2,0,0])
        self.assertEqual(frequency(nodes,roots[0])[1][2,3], 2)

    def test_empty(self):
        nodes,roots,_ = compile_caps([],{}, {}, [(0,0),(-1,0),(0,-1)])
        self.assertEqual([nodes[r][0] for r in roots], [1,0,0])

    def test_caps(self):
        with self.assertRaises(OverflowError):
            compile_caps([(-1,)],{(-1,0):1},{(-1,0):1},[(1,1)],limit=0)
