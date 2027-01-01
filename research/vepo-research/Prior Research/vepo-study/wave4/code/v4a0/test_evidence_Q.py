import unittest
import queue_report as q

class Evidence(unittest.TestCase):
    def test_bad_types_and_nonfinite_timings(self):
        row={"case":"single4","method":"bisect","labels":"abXc","selected":"abc","runs":[{"set":"abXc","pass":False,"seconds":1},{"set":"abc","pass":True,"seconds":1}],"checks":1,"total":2,"ok":True,"select_s":1,"wall_s":2}
        q.validate(row)
        for field,value in (("checks",True),("total",1.5),("select_s",float('inf')),("wall_s",True),("ok",1)):
            bad=dict(row); bad[field]=value
            with self.assertRaises(ValueError): q.validate(bad)
        bad=dict(row); bad["runs"]=[dict(row["runs"][0], seconds=True),row["runs"][1]]
        with self.assertRaises(ValueError): q.validate(bad)
