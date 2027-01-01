import unittest
from queue_report import validate

class ValidationEvidence(unittest.TestCase):
    def test_bad_scalar_types_rejected(self):
        for value in (True,float("nan"),float("inf")):
            with self.assertRaises((ValueError, KeyError)):
                validate({"case":"clean4","selected":"", "runs":[],"labels":[],"total":value,"checks":0,"select_s":1,"wall_s":2,"ok":True,"method":"queue"})
