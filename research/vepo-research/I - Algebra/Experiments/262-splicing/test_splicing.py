import unittest

from splicing import factor
from itertools import product


def build(paths):
    nodes = [(0,()),(1,())]
    roots = []
    for p in paths:
        r = 1
        a = -1
        for b in p:
            nodes.append((1,(((a,b),r),)))
            r = len(nodes)-1
            a = b
        roots.append(r)
    return nodes,roots


class Language(unittest.TestCase):
    def test_correlation(self):
        p = [(a,2,b,5) for a in [0,1] for b in [3,4]]
        f = factor(*build([p[0],p[3]]))
        self.assertEqual(f.unconstrained,4)
        self.assertEqual(len(f.states[2]),2)
        self.assertEqual(f.cuts,(-1,5))
        all_four = factor(*build(p+p))
        self.assertEqual(all_four.sizes,(2,2))
        self.assertEqual({all_four.select(x) for x in product(range(2),repeat=2)},set(p))

    def test_emptyword(self):
        self.assertEqual(factor(*build([()])).select(()),())
        with self.assertRaises(ValueError):
            factor(*build([]))

    def test_invalid(self):
        f = factor(*build([(0,)]))
        with self.assertRaises(ValueError):
            f.interval(0,1)
        with self.assertRaises(OverflowError):
            factor(*build([(0,)]),limit=0)
