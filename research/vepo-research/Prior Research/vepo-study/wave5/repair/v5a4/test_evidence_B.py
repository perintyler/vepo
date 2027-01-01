import math
import unittest
from scripts.bench_guard import judge

class JudgeTests(unittest.TestCase):
    def test_valid_thresholds_and_end_optional(self):
        self.assertEqual(judge({"loadavg": [0.5, 99]}, None, 2, 0.2, 0.5), [])
        self.assertEqual(judge({"loadavg": [1.1]}, {"loadavg": [1.2]}, 2, 0.2, 0.5), [])
        self.assertEqual(judge({"loadavg": [1.1]}, None, 2, 0.2, 0.5), ["load 1.10 at start is above 1.0 (0.5 x 2 cores)"])

    def test_invalid_start_snapshots_report_reasons(self):
        for snapshot in ({}, {"loadavg": []}, {"loadavg": None}, {"loadavg": "1"}, {"loadavg": ["1"]}, {"loadavg": [True]}, {"loadavg": [-1]}, {"loadavg": [float("nan")]}, {"loadavg": [float("inf")]}, None):
            with self.subTest(snapshot=snapshot):
                self.assertTrue(judge(snapshot, None, 2, 0, 0.5))

    def test_invalid_end_and_parameters(self):
        self.assertTrue(judge({"loadavg": [0]}, {}, 2, 0, 0.5))
        for cpus, own, fraction in ((True, 0, .5), (0, 0, .5), (2, True, .5), (2, 0, float("inf")), (2, 0, 1e308)):
            with self.subTest(cpus=cpus, own=own, fraction=fraction):
                self.assertTrue(judge({"loadavg": [0]}, None, cpus, own, fraction))
