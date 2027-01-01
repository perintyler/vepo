CASES = [
    (
        "finite_fractional_timing",
        'return type(value) is int or (type(value) is float and math.isfinite(value))',
        'return type(value) is int or (type(value) is float and value.is_integer() and math.isfinite(value))',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_fractional_timings_are_valid(self):
        labels = queue_report.CASES["clean4"]
        row = dict(
            case="clean4", labels=labels, selected=labels, method="queue",
            accepted=labels, checks=1, total=2, select_s=0.25, wall_s=0.75,
            ok=True, runs=[{"set": labels, "pass": True, "seconds": 0.125}] * 2,
        )
        queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "zero_run_duration",
        'or r["seconds"] < 0',
        'or r["seconds"] <= 0',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_zero_duration_is_valid(self):
        labels = queue_report.CASES["clean4"]
        row = dict(
            case="clean4", labels=labels, selected=labels, method="queue",
            accepted=labels, checks=1, total=2, select_s=1, wall_s=2,
            ok=True, runs=[{"set": labels, "pass": True, "seconds": 0}] * 2,
        )
        queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "wall_time_must_exceed_selection_time",
        'or row["wall_s"] <= row["select_s"]',
        'or row["wall_s"] < row["select_s"]',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_equal_wall_and_selection_times_are_invalid(self):
        labels = queue_report.CASES["clean4"]
        row = dict(
            case="clean4", labels=labels, selected=labels, method="queue",
            accepted=labels, checks=1, total=2, select_s=1, wall_s=1,
            ok=True, runs=[{"set": labels, "pass": True, "seconds": 1}] * 2,
        )
        with self.assertRaises(ValueError):
            queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "nonzero_trial_uses_shifted_schedule",
        'or r.get("injected") != ((i + row["trial"]) % 5 == 0)',
        'or r.get("injected") != (i % 5 == 0)',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_flake_schedule_shifts_with_trial(self):
        labels = queue_report.CASES["flake4"]
        runs = [
            {"set": labels, "pass": i != 4, "injected": i == 4, "seconds": 1}
            for i in range(6)
        ]
        row = dict(
            case="flake4", labels=labels, selected=labels, method="queue",
            accepted=labels, trial=1, checks=3, total=6, select_s=1, wall_s=2,
            ok=True, runs=runs,
        )
        queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "successful_audit_does_not_replace_earlier_success",
        'for r in runs[:-quorum]):',
        'for r in runs):',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_audit_cannot_supply_the_only_success(self):
        labels = queue_report.CASES["clean4"]
        runs = [
            {"set": labels, "pass": False, "seconds": 1},
            {"set": labels, "pass": True, "seconds": 1},
        ]
        row = dict(
            case="clean4", labels=labels, selected=labels, method="queue",
            accepted=labels, checks=1, total=2, select_s=1, wall_s=2,
            ok=True, runs=runs,
        )
        with self.assertRaises(ValueError):
            queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "flake_checks_must_form_complete_quorums",
        '        or row["checks"] % quorum\n',
        '',
        '''import unittest

import queue_report


class QueueReportTest(unittest.TestCase):
    def test_flake_checks_reject_an_incomplete_quorum(self):
        labels = queue_report.CASES["flake4"]
        runs = [
            {"set": labels, "pass": i % 5 != 0, "injected": i % 5 == 0, "seconds": 1}
            for i in range(7)
        ]
        row = dict(
            case="flake4", labels=labels, selected=labels, method="queue",
            accepted=labels, trial=0, checks=4, total=7, select_s=1, wall_s=2,
            ok=True, runs=runs,
        )
        with self.assertRaises(ValueError):
            queue_report.validate(row)


if __name__ == "__main__":
    unittest.main()
''',
    ),
]
