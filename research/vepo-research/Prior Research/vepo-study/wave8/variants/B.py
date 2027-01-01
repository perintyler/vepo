CASES = [
    (
        "report_each_invalid_parameter",
        '''    if not valid_fraction:
        reasons.append("invalid load fraction''',
        '''    elif not valid_fraction:
        reasons.append("invalid load fraction''',
        '''import unittest

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_reports_cpu_and_fraction_errors(self):
        reasons = bench_guard.judge({"loadavg": [0]}, None, 0, 0, -1)
        self.assertTrue(any("CPU count" in reason for reason in reasons))
        self.assertTrue(any("load fraction" in reason for reason in reasons))


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "preserve_start_limit_with_invalid_harness_load",
        '''    if valid_cpus and valid_fraction:
        try:
            limits["start"] = cpus * fraction''',
        '''    if valid_cpus and valid_fraction and valid_own_load:
        try:
            limits["start"] = cpus * fraction''',
        '''import unittest

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_judges_start_with_invalid_harness_load(self):
        reasons = bench_guard.judge({"loadavg": [3]}, None, 4, -1, 0.5)
        self.assertIn("load 3.00 at start is above 2.0 (0.5 x 4 cores)", reasons)


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "keep_exact_rational_limit",
        '''        if limit is not None and load > limit:
''',
        '''        if limit is not None and load > float(limit):
''',
        '''import unittest
from fractions import Fraction

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_exact_fractional_boundary_is_quiet(self):
        threshold = Fraction(1, 3)
        self.assertEqual(
            bench_guard.judge({"loadavg": [threshold]}, None, 1, 0, threshold),
            [],
        )


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "handle_raised_end_overflow",
        '''            except (ArithmeticError, TypeError):
                limits["end"] = math.inf''',
        '''            except TypeError:
                limits["end"] = math.inf''',
        '''import unittest

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_end_limit_reports_arithmetic_overflow(self):
        quiet = {"loadavg": [0]}
        reasons = bench_guard.judge(quiet, quiet, 1, 10**400, 0.5)
        self.assertTrue(any("finite load limit at end" in reason for reason in reasons))


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "report_bad_snapshot_despite_overflow",
        '''            reasons.append(f"cannot compute a finite load limit at {when}")
            limit = None''',
        '''            reasons.append(f"cannot compute a finite load limit at {when}")
            continue''',
        '''import unittest

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_overflow_does_not_hide_invalid_snapshot(self):
        reasons = bench_guard.judge({}, None, 4, 0, 1e308)
        self.assertTrue(any("finite load limit at start" in reason for reason in reasons))
        self.assertTrue(any("one-minute load at start" in reason for reason in reasons))


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "accept_mapping_snapshots",
        '''        loads = snapshot.get("loadavg") if isinstance(snapshot, Mapping) else None''',
        '''        loads = snapshot.get("loadavg") if isinstance(snapshot, dict) else None''',
        '''import unittest
from types import MappingProxyType

import bench_guard


class JudgeTest(unittest.TestCase):
    def test_read_only_mapping_can_supply_a_load(self):
        quiet = MappingProxyType({"loadavg": [0]})
        self.assertEqual(bench_guard.judge(quiet, None, 4, 0, 0.5), [])


if __name__ == "__main__":
    unittest.main()
''',
    ),
]
