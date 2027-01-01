import unittest
from implicit import Paths,Term,certify,dot,recognize


def star(rows):
    end = 1+len(rows)
    edges = {}
    for i,r in enumerate(rows,1):
        edges[0,i] = tuple(r)
        edges[i,end] = (0,)*len(r)
    return Paths(0,end,edges)


class TestImplicit(unittest.TestCase):
    def test_signed(self):
        a,b = star([[-9],[4],[12]]),star([[1],[2]])
        terms = recognize(a,b)
        self.assertTrue(terms)
        self.assertIsNone(certify(a,b,terms))
        wrong = Term((1,),(-9,)),Term((2,),(12,))
        self.assertIsNotNone(certify(a,b,wrong))

    def test_high(self):
        g = star([(1,0,0),(0,1,0),(0,0,1)])
        self.assertIsNone(recognize(g,g))
        self.assertRaises(ValueError,Paths,0,1,{(0,1):(True,)})
        self.assertRaises(ValueError,Paths(0,2,{(0,1):(1,)}).basis)
