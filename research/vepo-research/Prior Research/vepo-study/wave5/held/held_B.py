import unittest

import bench_guard


class JudgeTests(unittest.TestCase):
    def assert_unjudgeable_at_each_stage(self, snapshot):
        quiet = {"loadavg": [0]}
        for start, end, stage in ((snapshot, quiet, "start"), (quiet, snapshot, "end")):
            with self.subTest(stage=stage, snapshot=snapshot):
                reasons = bench_guard.judge(start, end, cpus=8, own_load=2, fraction=0.25)
                self.assertEqual(len(reasons), 1)
                self.assertIn(stage, reasons[0].lower())
                self.assertIn("load", reasons[0].lower())

    def assert_noisy_configuration(self, **changes):
        config = {"cpus": 8, "own_load": 2, "fraction": 0.25}
        config.update(changes)
        reasons = bench_guard.judge({"loadavg": [0]}, {"loadavg": [0]}, **config)
        self.assertTrue(reasons)
        self.assertTrue(all(isinstance(reason, str) and reason.strip() for reason in reasons))

    def test_missing_load(self):
        self.assert_unjudgeable_at_each_stage({})
        self.assert_unjudgeable_at_each_stage({"loadavg": None})

    def test_empty_load(self):
        self.assert_unjudgeable_at_each_stage({"loadavg": []})
        self.assert_unjudgeable_at_each_stage({"loadavg": ()})

    def test_load_requires_list_or_tuple(self):
        for value in (False, 0, 1.5, "", "0.5", {0: 0}):
            self.assert_unjudgeable_at_each_stage({"loadavg": value})

    def test_nonnumeric_first_load(self):
        for value in (None, "0.5", {}, []):
            self.assert_unjudgeable_at_each_stage({"loadavg": [value, 0, 0]})

    def test_boolean_first_load(self):
        for value in (False, True):
            self.assert_unjudgeable_at_each_stage({"loadavg": (value,)})

    def test_negative_first_load(self):
        self.assert_unjudgeable_at_each_stage({"loadavg": [-0.0001]})

    def test_nonfinite_first_load(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            self.assert_unjudgeable_at_each_stage({"loadavg": [value]})

    def test_both_unjudgeable_snapshots_get_reasons(self):
        reasons = bench_guard.judge({}, {"loadavg": [-1]}, cpus=8, own_load=2, fraction=0.25)
        self.assertEqual(len(reasons), 2)
        for stage in ("start", "end"):
            self.assertEqual(sum(stage in reason.lower() for reason in reasons), 1)

    def test_none_end_means_unrequested(self):
        self.assertEqual(bench_guard.judge({"loadavg": [0]}, None, 8, 2, 0.25), [])

    def test_unjudgeable_start_preserves_valid_noisy_end_reason(self):
        reasons = bench_guard.judge({}, {"loadavg": [5]}, 8, 2, 0.25)
        self.assertEqual(len(reasons), 2)
        self.assertTrue(any("start" in reason.lower() for reason in reasons))
        self.assertIn("load 5.00 at end is above 4.0 (0.25 x 8 cores + 2 for the harness itself)", reasons)

    def test_later_entries_ignored_at_exact_limits(self):
        start = {"loadavg": [2, float("inf"), -1]}
        end = {"loadavg": (4, object(), None)}
        self.assertEqual(bench_guard.judge(start, end, 8, 2, 0.25), [])

    def test_valid_over_limit_reasons_preserve_exact_text(self):
        start = {"loadavg": [2.125]}
        end = {"loadavg": (4.25,)}
        self.assertEqual(
            bench_guard.judge(start, end, 8, 2, 0.25),
            [
                "load 2.12 at start is above 2.0 (0.25 x 8 cores)",
                "load 4.25 at end is above 4.0 (0.25 x 8 cores + 2 for the harness itself)",
            ],
        )

    def test_zero_fraction_and_own_load_are_valid(self):
        snap = {"loadavg": [0]}
        self.assertEqual(bench_guard.judge(snap, snap, cpus=1, own_load=0, fraction=0), [])

    def test_cpus_requires_positive_integer(self):
        for cpus in (0, -1, True, False, 8.0, "8", None):
            with self.subTest(cpus=cpus):
                self.assert_noisy_configuration(cpus=cpus)

    def test_fraction_requires_finite_nonnegative_number(self):
        for fraction in (True, False, "0.25", None, -0.01, float("nan"), float("inf"), float("-inf")):
            with self.subTest(fraction=fraction):
                self.assert_noisy_configuration(fraction=fraction)

    def test_own_load_requires_finite_nonnegative_number(self):
        for own_load in (True, False, "2", None, -0.01, float("nan"), float("inf"), float("-inf")):
            with self.subTest(own_load=own_load):
                self.assert_noisy_configuration(own_load=own_load)

    def test_start_limit_overflow(self):
        for config in ({"cpus": 8, "fraction": 1e308}, {"cpus": 10**400}):
            with self.subTest(config=config):
                self.assert_noisy_configuration(**config)

    def test_end_limit_overflow(self):
        self.assert_noisy_configuration(cpus=1, fraction=1e308, own_load=1e308)

    def test_refusal_pre_record_quiet_and_allow(self):
        noisy = {"load": {"noisy": True, "noisy_reasons": ["cannot judge start load"]}}
        self.assertEqual(
            bench_guard.refuse_noisy(noisy, "case"),
            "case: noisy run (cannot judge start load)",
        )
        self.assertIsNone(bench_guard.refuse_noisy(noisy, "case", allow=True))
        self.assertIsNone(bench_guard.refuse_noisy({"load": {"noisy": False}}, "case"))
        self.assertIsNone(bench_guard.refuse_noisy({}, "case"))


if __name__ == "__main__":
    unittest.main()
