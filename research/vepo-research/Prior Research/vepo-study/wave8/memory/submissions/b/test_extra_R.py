import json
from pathlib import Path
import sys
import tempfile
import unittest

import replay_trace


class ReplayTimingBoundaryTests(unittest.TestCase):
    def parse(self, *rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    def legacy(self, ms):
        return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

    def test_submicrosecond_sign_is_checked_before_truncation(self):
        records, malformed = self.parse(
            self.legacy(-0.0009),
            self.legacy(" -0.0009 "),
            self.legacy(0.0009),
            self.legacy("-0.0"),
            self.legacy(" 2.5e-3 "),
        )
        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, 0), (4, 0), (5, 2)],
        )

    def test_large_finite_scaling_and_unconvertible_json_types(self):
        records, malformed = self.parse(
            self.legacy("1e305"),
            self.legacy("2e306"),
            self.legacy({"value": 1}),
            self.legacy([1]),
            self.legacy(1.125),
        )
        self.assertEqual(malformed, 1)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(1, int(1e305 * 1000)), (3, 0), (4, 0), (5, 1125)],
        )

    def test_real_decoder_limits_preserve_following_physical_lines(self):
        digit_limit = sys.int_info.str_digits_check_threshold
        old_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, old_limit)
        sys.set_int_max_str_digits(digit_limit)

        too_many_digits = "1" * (digit_limit + 1)
        depth = sys.getrecursionlimit() + 1
        nested = "[" * depth + "0" + "]" * depth
        modern = {
            "surface": "rg_shim",
            "mode": "native",
            "args": ["modern"],
            "ms": "-Infinity",
            "duration_us": 87,
        }
        records, malformed = self.parse(
            f'{{"surface":"rg_shim","value":{too_many_digits}}}',
            " \t ",
            f'{{"surface":"rg_shim","value":{nested}}}',
            json.dumps(modern),
        )
        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{**modern, "_line": 4}])
