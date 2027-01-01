import unittest
import proc_sampler as ps

class Evidence(unittest.TestCase):
    def test_root_cycle_and_reset(self):
        t=ps.TreeTracker(10, match=lambda p,x: True)
        t.observe({10:ps.Proc(10,4,8,"root"), 11:ps.Proc(10,2,2,"child")},0)
        self.assertEqual(t.peak_rss_kb,2)
        t.observe({11:ps.Proc(1,2,1,"detached")},1)
        self.assertEqual(t.detached_cpu_s(),1)
        t.observe({11:ps.Proc(1,2,3,"detached")},2)
        self.assertEqual(t.detached_cpu_s(),3)
        t.observe({11:ps.Proc(1,2,.5,"detached")},3)
        self.assertEqual(t.detached_cpu_s(),3.5)
