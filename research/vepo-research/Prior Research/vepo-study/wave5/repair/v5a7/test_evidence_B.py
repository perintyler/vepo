import unittest

from bench_guard import judge


class JudgeTests(unittest.TestCase):
    def test_invalid_snapshots_each_report_a_reason(self):
        invalid = (
            None, {}, {"loadavg": []}, {"loadavg": ()}, {"loadavg": 1},
            {"loadavg": "1"}, {"loadavg": {"0": 1}}, {"loadavg": [None]},
            {"loadavg": ["1"]}, {"loadavg": [True]}, {"loadavg": [-1]},
            {"loadavg": [float("nan")]}, {"loadavg": [float("inf")]},
            {"loadavg": [float("-inf")]},
        )
        for snapshot in invalid:
            with self.subTest(snapshot=snapshot):
                reasons = judge(snapshot, {}, 4, 1, 0.5)
                self.assertEqual(len(reasons), 2)
                self.assertIn("at start", reasons[0])
                self.assertIn("at end", reasons[1])
                if snapshot is not None:
                    reasons = judge({"loadavg": [0]}, snapshot, 4, 1, 0.5)
                    self.assertEqual(len(reasons), 1)
                    self.assertIn("at end", reasons[0])

    def test_valid_thresholds_and_exact_reasons(self):
        self.assertEqual(judge({"loadavg": (2, None)}, None, 4, 1, 0.5), [])
        self.assertEqual(judge({"loadavg": [2]}, {"loadavg": [3]}, 4, 1, 0.5), [])
        self.assertEqual(
            judge({"loadavg": [2.25]}, {"loadavg": (3.25,)}, 4, 1, 0.5),
            [
                "load 2.25 at start is above 2.0 (0.5 x 4 cores)",
                "load 3.25 at end is above 3.0 (0.5 x 4 cores + 1 for the harness itself)",
            ],
        )

    def test_invalid_threshold_inputs(self):
        snapshot = {"loadavg": [0]}
        for cpus in (0, -1, True, 4.0, "4"):
            with self.subTest(cpus=cpus):
                self.assertIn("cpus", judge(snapshot, None, cpus, 1, 0.5)[0])
        for value in (True, -1, "1", float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertIn("fraction", judge(snapshot, None, 4, 1, value)[0])
                self.assertIn("own_load", judge(snapshot, None, 4, value, 0.5)[0])
        self.assertEqual(len(judge({}, {}, 0, 1, 0.5)), 3)

    def test_overflowed_thresholds(self):
        snapshot = {"loadavg": [0]}
        self.assertIn("threshold at start", judge(snapshot, None, 2, 0, 1e308)[0])
        self.assertIn("threshold at start", judge(snapshot, None, 10**400, 0, 0.5)[0])
        self.assertIn("threshold at end", judge(snapshot, snapshot, 1, 1e308, 1e308)[0])
        self.assertEqual(judge(snapshot, None, 1, 1e308, 1e308), [])


if __name__ == "__main__":
    unittest.main()
