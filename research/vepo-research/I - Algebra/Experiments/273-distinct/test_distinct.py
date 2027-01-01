import unittest
from residual import compile_routes
from distinct import distinct


def diamonds(k):
    masks = {}
    for i in range(k):
        a = 3*i
        masks.update({(a,a+1):0,(a,a+2):1<<i,(a+1,a+3):0,(a+2,a+3):0})
    for i in range(k):
        a = 3*k
        masks.update({(a,a+i+1):1<<i,(a+i+1,4*k+1):0})
    return masks


class TestDistinct(unittest.TestCase):
    def test_sharp(self):
        m = diamonds(3)
        result = distinct(compile_routes(m,m,3))
        self.assertEqual(sum(a==9 for a,_ in result.arcs),7)
        self.assertEqual(result.size,12)
        self.assertEqual(len({result.select(i) for i in range(12)}),12)
        self.assertRaises(IndexError,result.select,12)

    def test_cap(self):
        m = diamonds(2)
        self.assertRaises(OverflowError,distinct,compile_routes(m,m),limit=1)
