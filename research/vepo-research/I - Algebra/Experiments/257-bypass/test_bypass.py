import unittest

from bypass import bypass, channels, two
from writer import abstract, strongest, verify
from routecover import covers
from synclabel import forbidden


class Boundary(unittest.TestCase):
    def test_fork(self):
        ps = [(-1,), (-1,), (0, 1), (2,), (3,), (4,)]
        edges = [(i, j) for j,row in enumerate(ps) for i in row]
        m = dict(zip(edges, (1,2,1,2,1,2,3)))
        w = dict(zip(edges, (2,2,2,2,1,1,1)))
        self.assertEqual(abstract(ps,w,m,m)[0][4,5], 1)
        self.assertEqual(abstract(ps,w,*two(m))[0][4,5], 4)

    def test_bypass(self):
        g = bypass(3)
        self.assertEqual(g.check_snapshots(), 0)
        ps,m,w = g.parents,g.masks,g.weights
        best = abstract(ps,w,*strongest(ps,m))[0]
        for precise in (False, True):
            plan = channels(g,precise)
            self.assertTrue(verify(covers(ps,m)[0], forbidden(ps,m)[0], *plan))
            self.assertEqual(abstract(ps,w,*plan)[0]==best, precise)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            two({(-1,0):4})
