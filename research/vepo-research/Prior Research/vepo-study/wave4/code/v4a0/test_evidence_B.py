import unittest
import bench_guard as b

class Evidence(unittest.TestCase):
    def test_bad_snapshots_and_limits_are_noisy(self):
        for snap in ({}, {"loadavg":[]}, {"loadavg":[True]}, {"loadavg":[float('nan')]}, {"loadavg":[-1]}):
            self.assertTrue(b.judge(snap,None,2,0,.5))
        self.assertTrue(b.judge({"loadavg":[0]},None,True,0,.5))
        self.assertTrue(b.judge({"loadavg":[0]},None,2,float('inf'),.5))
        self.assertEqual(b.judge({"loadavg":[1]},None,2,0,.5),[])
