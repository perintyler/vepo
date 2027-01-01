import unittest
from atlas import build
from guards import Leaf
from guardplan import GuardPlan,workflow


class TestReoptimization(unittest.TestCase):
    def test_switch(self):
        x,y = b'a/b/x',b'y'
        leaves = [Leaf(0o100644,bytes([i])) for i in range(7)]
        z,w = leaves[:2]
        scripts = {(-1,0):[(x,None,z),(y,None,z)],(0,1):[(x,z,None)],(1,7):[(x,None,w)],
                   (0,2):[(x,z,w),(y,z,w)]}
        for i in range(2,7):
            scripts[i,i+1] = [(y,leaves[i-1],leaves[i%6])]
        g = GuardPlan(scripts,[x,y])
        old,_ = build(workflow(g.compiled,[x,y],optimized=False))
        self.assertEqual([r['cost'] for r in old],[[22,22,3]])
        self.assertEqual([r['cost'] for r in g.rows],[[17,17,22],[18,18,3]])
        self.assertEqual(g.execute({},0,[])[1],{x:w,y:z})
        self.assertIsNone(g.execute({b'a':w},1,[])[1])

    def test_empty(self):
        p = GuardPlan({},[])
        self.assertEqual(p.execute({},0,[])[1],{})
        self.assertEqual(GuardPlan({},[b'x']).rows,[])
