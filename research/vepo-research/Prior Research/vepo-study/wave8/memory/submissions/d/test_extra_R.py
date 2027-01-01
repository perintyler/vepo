import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ReplayTraceBoundaryTests(unittest.TestCase):
    @staticmethod
    def parse(*rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(rows), encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    @staticmethod
    def legacy(ms):
        return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

    def test_rejects_negative_before_truncation_but_accepts_signed_zero(self):
        records, malformed = self.parse(
            self.legacy("-0.0001"),
            self.legacy("-0.0"),
            self.legacy(" +0.0019 "),
            self.legacy(0.0001),
        )

        self.assertEqual(malformed, 1)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(2, 0), (3, 1), (4, 0)],
        )

    def test_distinguishes_conversion_fallback_from_numeric_overflow(self):
        large_ms = 1e305
        records, malformed = self.parse(
            self.legacy({"value": 4}),
            self.legacy([4]),
            '{"mode":"native","args":[],"ms":1e400}',
            self.legacy(large_ms),
            self.legacy("1e306"),
            '   ',
            '{"surface":"rg_shim","mode":"modern","args":[],"ms":"1e306","duration_us":7}',
        )

        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(1, 0), (2, 0), (4, int(large_ms * 1000)), (7, 7)],
        )
        self.assertEqual(records[2]["args"], ["needle"])
        self.assertEqual(records[-1]["ms"], "1e306")

    def test_real_decoder_limits_skip_rows_and_keep_physical_positions(self):
        digit_limit = sys.int_info.str_digits_check_threshold
        oversized_number = "9" * (digit_limit + 1)
        depth = sys.getrecursionlimit() + 1
        nested_array = "[" * depth + "0" + "]" * depth

        original_limit = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(digit_limit)
        try:
            records, malformed = self.parse(
                '{"surface":"before"}',
                '{"surface":"rg_shim","duration_us":' + oversized_number + '}',
                "",
                '{"surface":"rg_shim","args":' + nested_array + '}',
                self.legacy("2.5"),
            )
        finally:
            sys.set_int_max_str_digits(original_limit)

        self.assertEqual(malformed, 2)
        self.assertEqual([record["_line"] for record in records], [1, 5])
        self.assertEqual(records[0]["surface"], "before")
        self.assertEqual(records[-1]["duration_us"], 2500)
