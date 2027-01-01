import unittest
from proc_sampler import Proc, TreeTracker

class TreeTrackerEvidence(unittest.TestCase):
    def test_root_ancestor_cycle_excluded_and_cpu_reset_accumulates(self):
        t=TreeTracker(1)
        t.observe({1:Proc(1,1,5,"root"),2:Proc(1,2,1,"kid"),3:Proc(4,1,2,"anc"),4:Proc(3,1,1,"cycle")},0)
        self.assertEqual(t.seen,{2})
        self.assertEqual(t.detached_cpu_s(),0)
        t.observe({2:Proc(9,2,3,"kid")},1)
        self.assertEqual(t.detached_cpu_s(),2)
        t.observe({2:Proc(9,2,0.5,"kid")},2)
        self.assertEqual(t.detached_cpu_s(),2.5)
