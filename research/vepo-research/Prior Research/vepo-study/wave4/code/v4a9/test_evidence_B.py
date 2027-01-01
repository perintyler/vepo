import unittest

from bench_guard import judge, refuse_noisy


class BenchGuardEvidence(unittest.TestCase):
    def test_unusable_snapshots_give_a_reason_for_each_supplied_phase(self):
        for snapshot in (
            {},
            None,
            [],
            {"loadavg": None},
            {"loadavg": "1"},
            {"loadavg": {0: 1}},
            *({"loadavg": [value]} for value in (True, -1, "1", float("inf"), float("nan"))),
            {"loadavg": []},
            {"loadavg": ()},
        ):
            with self.subTest(snapshot=snapshot):
                start_reasons = judge(snapshot, None, 10, 1, 0.5)
                self.assertEqual(len(start_reasons), 1)
                self.assertIn("start", start_reasons[0])
                if snapshot is not None:
                    reasons = judge(snapshot, snapshot, 10, 1, 0.5)
                    self.assertEqual(len(reasons), 2)
                    self.assertTrue(any("start" in reason for reason in reasons))
                    self.assertTrue(any("end" in reason for reason in reasons))

    def test_threshold_is_inclusive_and_only_the_first_load_matters(self):
        self.assertEqual(judge({"loadavg": (5, "ignored")}, {"loadavg": [6, None]}, 10, 1, 0.5), [])
        self.assertEqual(
            judge({"loadavg": [5.1]}, {"loadavg": [6.2]}, 10, 1, 0.5),
            [
                "load 5.10 at start is above 5.0 (0.5 x 10 cores)",
                "load 6.20 at end is above 6.0 (0.5 x 10 cores + 1 for the harness itself)",
            ],
        )

    def test_invalid_parameters_and_overflowed_thresholds_are_noisy(self):
        sample = {"loadavg": [0]}
        for cpus, own_load, fraction in (
            (True, 1, 0.5),
            (0, 1, 0.5),
            (1.0, 1, 0.5),
            (1, True, 0.5),
            (1, -1, 0.5),
            (1, float("inf"), 0.5),
            (1, 1, False),
            (1, 1, -0.5),
            (1, 1, float("nan")),
            (10**400, 1, 0.5),
            (10, 1, 1e308),
            (1, 1e308, 1e308),
        ):
            with self.subTest(cpus=cpus, own_load=own_load, fraction=fraction):
                self.assertTrue(judge(sample, sample, cpus, own_load, fraction))

    def test_refusal_respects_allow_and_legacy_records(self):
        reasons = judge({}, None, 10, 1, 0.5)
        meta = {"load": {"noisy": True, "noisy_reasons": reasons}}
        self.assertIn(reasons[0], refuse_noisy(meta, "run"))
        self.assertIsNone(refuse_noisy(meta, "run", allow=True))
        self.assertIsNone(refuse_noisy({}, "run"))


if __name__ == "__main__":
    unittest.main()
