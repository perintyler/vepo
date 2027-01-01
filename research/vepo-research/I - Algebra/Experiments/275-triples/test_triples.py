import unittest
from triples import triples


class TripleTest(unittest.TestCase):
    def test_trade(self):
        ps = [[-1],[-1],[0,1]]
        m = {(-1,0):1,(-1,1):2,(0,2):1,(1,2):1}
        w = {(-1,0):1,(-1,1):3,(0,2):1,(1,2):1}
        rows,_ = triples(ps,m,w)
        self.assertEqual([r[:3] for r in rows],[(2,2,1),(4,3,0)])
        self.assertRaises(OverflowError,triples,ps,m,w,moves=1)

    def test_empty(self):
        self.assertEqual(triples([],{},{} )[0][0][:3],(0,0,0))
        self.assertRaises(ValueError,triples,[[]],{}, {})
