import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingBoundaryTests(unittest.TestCase):
    def parse(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(rows), encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    @staticmethod
    def legacy(ms):
        return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

    def test_scaling_rejects_negative_submicrosecond_and_string_overflow(self):
        large_finite = 1e305
        rows = [
            self.legacy("-0.0001"),
            self.legacy("-0.0"),
            self.legacy("  0.0009  "),
            self.legacy("1e306"),
            " \t ",
            self.legacy(large_finite),
            self.legacy(" 2.9999e-3 "),
        ]
        records, malformed = self.parse(rows)
        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(2, 0), (3, 0), (6, int(large_finite * 1000)), (7, 2)],
        )

    def test_unconvertible_json_values_fall_back_and_modern_rows_keep_ms(self):
        modern = {
            "surface": "rg_shim",
            "mode": "native",
            "args": ["needle"],
            "ms": "1e306",
            "duration_us": 175,
        }
        records, malformed = self.parse([
            self.legacy([]),
            self.legacy({"value": 5}),
            json.dumps(modern),
        ])
        self.assertEqual(malformed, 0)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(1, 0), (2, 0), (3, 175)],
        )
        self.assertEqual(records[2], {**modern, "_line": 3})

    def test_real_decoder_limits_do_not_hide_following_records(self):
        limit = sys.int_info.str_digits_check_threshold
        too_long = '{"surface":"cli","payload":' + "9" * (limit + 1) + "}"
        depth = max(10_000, sys.getrecursionlimit() + 1)
        too_deep = '{"surface":"cli","payload":' + "[" * depth + "0" + "]" * depth + "}"
        previous_limit = sys.get_int_max_str_digits()
        try:
            sys.set_int_max_str_digits(limit)
            records, malformed = self.parse([
                too_long,
                '{"surface":"cli"}',
                "",
                too_deep,
                self.legacy("0.125"),
            ])
        finally:
            sys.set_int_max_str_digits(previous_limit)
        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["surface"]) for record in records],
            [(2, "cli"), (5, "rg_shim")],
        )
        self.assertEqual(records[-1]["duration_us"], 125)
