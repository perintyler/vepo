import importlib.util
import math
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("bench_guard", HERE / "bench_guard.py")
bench_guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench_guard)


class JudgeEvidenceTest(unittest.TestCase):
    def test_missing_and_malformed_measurements_have_side_specific_reasons(self):
        for snap in ({}, {"loadavg": None}, {"loadavg": []}, {"loadavg": "1.0"}, {"loadavg": [True]}, {"loadavg": ["1"]}, {"loadavg": [-1]}, {"loadavg": [math.inf]}):
            with self.subTest(snap=snap):
                reasons = bench_guard.judge(snap, {"loadavg": [1]}, 2, 0, 0.5)
                self.assertTrue(any("start" in r for r in reasons), reasons)
        reasons = bench_guard.judge({"loadavg": [1]}, {"loadavg": [float("nan")]}, 2, 0, 0.5)
        self.assertTrue(any("end" in r for r in reasons), reasons)

    def test_none_end_skips_end_measurement(self):
        self.assertEqual(bench_guard.judge({"loadavg": [1]}, None, 2, 0, 0.5), [])

    def test_invalid_limits_are_noisy(self):
        good = {"loadavg": [0]}
        for cpus in (0, -1, 1.0, True):
            self.assertTrue(bench_guard.judge(good, None, cpus, 0, 0.5), cpus)
        for own, fraction in ((-1, 0.5), (True, 0.5), (float("inf"), 0.5), (0, -1), (0, True), (0, float("nan"))):
            self.assertTrue(bench_guard.judge(good, None, 2, own, fraction), (own, fraction))
        self.assertTrue(bench_guard.judge(good, None, 10**1000, 0, 1e308))

    def test_valid_threshold_boundaries_are_unchanged(self):
        snap = lambda load: {"loadavg": [load]}  # noqa: E731
        self.assertEqual(bench_guard.judge(snap(5.0), snap(6.0), 10, 1, 0.5), [])
        self.assertEqual(len(bench_guard.judge(snap(5.1), snap(6.1), 10, 1, 0.5)), 2)
        self.assertEqual(bench_guard.judge(snap(1), snap(12.9), 10, 8, 0.5), [])


if __name__ == "__main__":
    unittest.main()
