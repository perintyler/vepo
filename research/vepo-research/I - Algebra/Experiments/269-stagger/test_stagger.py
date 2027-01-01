import unittest
from stagger import factor


class StaggerTest(unittest.TestCase):
    def test_parity(self):
        for d,sizes in enumerate(((1,1),(1,1),(2,2),(2,3),(3,3),(3,4))):
            l,r = factor([[0,0],[0,d]])
            self.assertEqual((l.size(),r.size()),sizes)
            x,y = l.offer([1,0]),r.offer([1,0])
            i,j = x.select(y.signal),y.select(x.signal)
            self.assertEqual(2-i-j+d*i*j,min(1,d))

    def test_reject(self):
        self.assertRaises(ValueError,factor,[[0,1,1],[1,0,1],[1,1,0]])
        self.assertRaises(ValueError,factor([[0]])[0].offer,[False])
