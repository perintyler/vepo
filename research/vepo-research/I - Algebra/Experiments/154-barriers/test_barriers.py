import unittest

from barriers import synthesize
from guards import Leaf, apply, compile_edits


def problem(n, arcs):
    roots = [str(i).encode() for i in range(n)]
    values = [Leaf(0o100644, str(i).encode()) for i in range(n+len(arcs))]
    return synthesize(roots, values[:n], [(u,v,x) for (u,v),x in zip(arcs,values[n:])])


class Barriers(unittest.TestCase):
    def test_triangle(self):
        r = problem(3, [(0,1), (1,2), (2,0)])
        self.assertEqual((r.saved, len(r.atoms)), (2, 10))
        self.assertEqual(compile_edits(r.atoms), r.plan)
        t = dict(r.plan.inputs)
        self.assertIsNone(apply(r.plan, t | {b'0/unseen': next(iter(t.values()))}))

    def test_parallel(self):
        r = problem(2, [(0,1), (0,1), (1,0)])
        self.assertEqual((r.saved,r.order), (2,(1,0)))

    def test_empty(self):
        self.assertEqual(problem(0, []).atoms, ())
