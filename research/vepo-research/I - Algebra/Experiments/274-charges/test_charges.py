import unittest
from charges import prune


def stages(rows):
    a = 0
    m = {}
    for row in rows:
        b = a+len(row)+1
        for j,mask in enumerate(row,a+1):
            m[a,j],m[j,b] = 0,mask
        a = b
    return m


class TestCharges(unittest.TestCase):
    def test_grid(self):
        m = stages([[3,12],[5,10]])
        keep,best,trace = prune(m)
        self.assertEqual(keep,set(m))
        self.assertEqual(trace[0][1],(1,)*4)
        self.assertEqual(best[0],1)

    def test_frustration(self):
        m = stages([[5,10],[17,34],[20,40]])
        keep,best,trace = prune(m)
        self.assertEqual(keep,set(m))
        self.assertEqual(trace[0][1],(0,)*4)
        self.assertRaises(ValueError,prune,m,incumbent=(0,9))
        self.assertRaises(ValueError,prune,{(0,1):-1})
