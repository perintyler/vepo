from math import comb
import unittest
from stability import Region
from concessions import minimal_sets,obstructions


def threshold(n,k):
    jobs = []
    tails = []
    for j in range(2):
        a = -1
        for i in range(n):
            jobs.append([[a,2-int(j==0 and i<k),['x']]])
            a = len(jobs)-1
        tails.append([a,0,[]])
    jobs.append(tails)
    return Region(dict(jobs=jobs,target=['x']),[(2*n-k,2*n-k,comb(n,2))])


class TestConcessions(unittest.TestCase):
    def test_chain(self):
        d,w,s,_ = obstructions(threshold(8,4))
        self.assertEqual(d.size(d.minima(s)),70)
        self.assertEqual(d.size(d.minima(w)),56)
        self.assertEqual(d.withhold(s).bit_count(),5)
        self.assertEqual({x.bit_count() for x in minimal_sets(d,w)},{5})

    def test_small(self):
        d,w,s,_ = obstructions(threshold(1,1))
        self.assertEqual(w,0)
        self.assertEqual(list(minimal_sets(d,s)),[1])
        self.assertRaises(OverflowError,obstructions,threshold(3,2),terms=2)
