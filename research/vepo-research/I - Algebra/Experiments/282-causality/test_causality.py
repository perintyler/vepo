import unittest
from causality import CausalProgram
from guards import Leaf


class CausalTest(unittest.TestCase):
    def test_bridge(self):
        x = Leaf(0o100644,b'x')
        s = {(-1,0):[(b'a/x',None,x),(b'b',None,x)],
             (0,1):[(b'b',x,None),(b'c',None,x)],
             (1,2):[(b'a/y',None,x),(b'c',x,None)]}
        p = CausalProgram(s)
        self.assertEqual(p.capacity[1,2],p.baseline[1,2]+1)
        self.assertRaises(OverflowError,CausalProgram,s,limit=0)

    def test_reordered(self):
        x = Leaf(0o100644,b'x')
        s = {(-1,0):[(b'a/x',None,x)],(0,1):[(b'a/y',None,x)]}
        p = CausalProgram(s)
        self.assertEqual(p.capacity[0,1],0)
        self.assertIsNone(p.bind(p.capacity).execute({b'a':x},(-1,0,1),[(0,1),(-1,0)])[0])
