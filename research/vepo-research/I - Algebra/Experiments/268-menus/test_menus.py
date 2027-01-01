import unittest
from menus import codebook,dual,hull,recover,reply,signal,spread,transpose


class TestMenus(unittest.TestCase):
    def test_interval(self):
        c = ((1,5,2),(2,2,3))
        vs = hull(c)
        self.assertEqual(len(vs),5)
        self.assertEqual(set(map(lambda v: dual(c,v),vs)),set(hull(transpose(c))))
        self.assertEqual(max(spread(v,w) for v in vs for w in vs),4)
        book,clique = codebook(vs)
        self.assertEqual(len(clique),3)
        self.assertEqual(len(set(book.values())),3)
        a,b = (-1,0),(3,-1,4)
        j = reply(book,book[signal(c,a)],b)
        i = recover(c,a,j)
        self.assertEqual(c[i][j]+a[i]+b[j],1)

    def test_limits(self):
        for c in ([],[[]],[[1],[2,1]],[[True]]):
            self.assertRaises(ValueError,hull,c)
        self.assertRaises(OverflowError,hull,[[0,2],[1,0]],limit=1)
        self.assertRaises(ValueError,signal,[[0]],[.5])
        self.assertRaises(ValueError,reply,{(0,):0},0,[.5])
        self.assertEqual(hull([[4,1],[5,2]]),((0,-3),))
