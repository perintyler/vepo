import unittest

from bench_guard import judge


class BenchGuardTests(unittest.TestCase):
    def test_supplied_snapshots_require_a_valid_first_load(self):
        valid = {"loadavg": [0]}
        invalid = [
            {}, {"loadavg": None}, {"loadavg": []}, {"loadavg": "0"}, {"loadavg": {0: 0}},
            {"loadavg": ["0"]}, {"loadavg": [False]}, {"loadavg": [-1]},
            {"loadavg": [float("nan")]}, {"loadavg": [float("inf")]},
        ]
        self.assertEqual(len(judge(None, None, 4, 1, 0.5)), 1)
        for snapshot in invalid:
            with self.subTest(snapshot=snapshot):
                self.assertIn("at start", judge(snapshot, valid, 4, 1, 0.5)[0])
                self.assertIn("at end", judge(valid, snapshot, 4, 1, 0.5)[0])
        self.assertEqual(len(judge({}, {}, 4, 1, 0.5)), 2)
        self.assertEqual(judge(valid, None, 4, 1, 0.5), [])

    def test_thresholds_and_reasons(self):
        self.assertEqual(judge({"loadavg": (2, None)}, {"loadavg": [3, False]}, 4, 1, 0.5), [])
        self.assertEqual(
            judge({"loadavg": [2.01]}, {"loadavg": [3.01]}, 4, 1, 0.5),
            ["load 2.01 at start is above 2.0 (0.5 x 4 cores)",
             "load 3.01 at end is above 3.0 (0.5 x 4 cores + 1 for the harness itself)"],
        )

    def test_invalid_parameters_and_overflowed_limits(self):
        low = {"loadavg": [0]}
        for args in (
            (False, 1, 0.5), (0, 1, 0.5), (4.0, 1, 0.5),
            (4, float("nan"), 0.5), (4, False, 0.5), (4, -1, 0.5),
            (4, 1, float("inf")), (4, 1, True), (4, 1, -0.5), (4, 1, "0.5"),
        ):
            with self.subTest(args=args):
                self.assertTrue(judge(low, None, *args))
        self.assertIn("at start", judge(low, None, 4, 0, 1e308)[0])
        self.assertIn("at end", judge(low, low, 1, 1e308, 1e308)[0])
