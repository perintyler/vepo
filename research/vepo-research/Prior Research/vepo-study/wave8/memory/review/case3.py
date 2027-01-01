"""Regression coverage for timing boundaries in replay trace loading."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ReplayTraceTimingBoundaryTests(unittest.TestCase):
    def parse(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    def legacy(self, ms):
        return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

    def test_sign_checked_before_truncating_to_whole_microseconds(self):
        records, malformed = self.parse([
            self.legacy(-0.0001),
            self.legacy(" -0.0001 "),
            self.legacy(-0.0),
            self.legacy("-0.0"),
            self.legacy(0.0001),
            self.legacy(" 0.001953125 "),
        ])

        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, 0), (4, 0), (5, 0), (6, 1)],
        )

    def test_json_number_overflow_and_large_finite_scaling(self):
        records, malformed = self.parse([
            '{"mode":"native","args":[],"ms":1e400}',
            '{"mode":"native","args":[],"ms":"1e306"}',
            '{"mode":"native","args":[],"ms":1e304}',
            '{"mode":"native","args":[],"ms":[1]}',
        ])

        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, int(1e304 * 1000)), (4, 0)],
        )

    def test_oversized_json_integer_between_valid_records(self):
        limit = sys.int_info.str_digits_check_threshold
        previous_limit = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(limit)
        try:
            records, malformed = self.parse([
                self.legacy(2),
                " \t",
                '{"mode":"native","args":[],"ms":' + "8" * (limit + 1) + "}",
                '{"surface":"rg_shim","mode":"native","args":["needle"],'
                '"ms":"-1e400","duration_us":17}',
            ])
        finally:
            sys.set_int_max_str_digits(previous_limit)

        self.assertEqual(malformed, 1)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(1, 2000), (4, 17)],
        )
        self.assertEqual(records[1]["ms"], "-1e400")
        self.assertEqual(records[1]["args"], ["needle"])
