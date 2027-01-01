import unittest
from tieboxes import boxes,holes


class TieBoxesTest(unittest.TestCase):
    def test_sharp(self):
        for n in range(10):
            pts = [(i,i,n+1-i) for i in range(1,n+1)]
            self.assertEqual(len(holes(pts,(n+1,)*3)),2*n+1)

    def test_pairs(self):
        m = {(-1,0):1,(0,1):1,(-1,1):0}
        w = {e:1 for e in m}
        nodes,roots,_ = boxes([[-1],[-1,0]],m,w,[(2,2,q) for q in range(2)])
        self.assertEqual([nodes[r][0] for r in roots],[1,2])
        self.assertRaises(OverflowError,boxes,[[-1],[-1,0]],m,w,[(2,2,1)],states=0)
