import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import replay_trace


class ParseTraceTests(unittest.TestCase):
    def legacy(self, **fields):
        return json.dumps({"mode": "fallback", "args": ["needle"], **fields})

    def raw_legacy_time(self, timing):
        return '{"mode":"fallback","args":["needle"],"ms":' + timing + "}"

    def parse(self, *lines, with_stats=True):
        fixture = io.StringIO("\n".join(lines) + "\n")
        parse = replay_trace.parse_trace_file_with_stats if with_stats else replay_trace.parse_trace_file
        with patch.object(Path, "open", return_value=fixture):
            return parse(Path("synthetic-trace.jsonl"))

    def assert_skipped(self, line):
        first = self.legacy(ms=0.25)
        last = self.legacy(ms=1.125)
        records, malformed = self.parse(first, "", line, "   ", last)
        self.assertEqual(malformed, 1)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(1, 250), (5, 1125)],
        )

    def test_missing_ms_falls_back_to_zero(self):
        records, malformed = self.parse(self.legacy())
        self.assertEqual(malformed, 0)
        self.assertEqual(records[0]["duration_us"], 0)

    def test_null_ms_falls_back_to_zero(self):
        records, malformed = self.parse(self.legacy(ms=None))
        self.assertEqual(malformed, 0)
        self.assertEqual(records[0]["duration_us"], 0)

    def test_unconvertible_ms_falls_back_to_zero(self):
        lines = [self.legacy(ms=ms) for ms in ("unknown", [], {})]
        records, malformed = self.parse(*lines)
        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [0, 0, 0])

    def test_legacy_float_conversion_truncates_and_preserves_shape(self):
        records, malformed = self.parse(
            self.legacy(ms=1.8759, reason="unsupported_args"),
            self.legacy(ms=" \t2.1259 ", reason="unsupported_args"),
            self.legacy(ms=-0.0, reason="unsupported_args"),
        )
        self.assertEqual(malformed, 0)
        for expected_line, (record, expected_us) in enumerate(zip(records, (1875, 2125, 0)), 1):
            self.assertEqual(
                record,
                {
                    "schema": 0,
                    "surface": "rg_shim",
                    "args": ["needle"],
                    "mode": "fallback",
                    "reason": "unsupported_args",
                    "duration_us": expected_us,
                    "env": {},
                    "_line": expected_line,
                },
            )
        self.assertEqual(len(records), 3)

    def test_modern_record_fields_pass_through(self):
        modern = {
            "schema": 1,
            "surface": "rg_shim",
            "args": ["needle"],
            "mode": "fallback",
            "reason": "unsupported_args",
            "duration_us": 130,
            "ms": "-Infinity",
            "extra": {"slot": "example"},
        }
        records, malformed = self.parse("", json.dumps(modern))
        self.assertEqual(malformed, 0)
        self.assertEqual(records, [{**modern, "_line": 2}])

    def test_negative_numeric_ms_is_skipped_even_below_one_microsecond(self):
        for ms in (-2, -0.00001):
            with self.subTest(ms=ms):
                self.assert_skipped(self.legacy(ms=ms))

    def test_negative_string_ms_is_skipped(self):
        self.assert_skipped(self.legacy(ms=" -0.00001 "))

    def test_nonfinite_numeric_ms_is_skipped(self):
        for literal in ("NaN", "Infinity", "-Infinity", "1e999", "-1e999"):
            with self.subTest(literal=literal):
                self.assert_skipped(self.raw_legacy_time(literal))

    def test_nonfinite_string_ms_is_skipped(self):
        for ms in (" NaN ", "+inf", "-Infinity", "1e999", "-1e999"):
            with self.subTest(ms=ms):
                self.assert_skipped(self.legacy(ms=ms))

    def test_valid_json_integer_overflowing_float_is_skipped(self):
        self.assert_skipped(self.raw_legacy_time("1" + "0" * 350))

    def test_finite_ms_with_overflowing_scale_is_skipped(self):
        for ms in (1e307, "1e307"):
            with self.subTest(ms=ms):
                self.assert_skipped(self.legacy(ms=ms))

    def test_json_integer_over_digit_limit_is_skipped(self):
        previous_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, previous_limit)
        sys.set_int_max_str_digits(640)
        too_many_digits = "1" * 641
        self.assert_skipped('{"surface":"cli","count":' + too_many_digits + "}")

    def test_overly_nested_json_is_skipped(self):
        depth = 10_000
        nested = '{"surface":"cli","nested":' + "[" * depth + "0" + "]" * depth + "}"
        try:
            json.loads(nested)
        except RecursionError:
            self.assert_skipped(nested)
        else:
            self.skipTest("stdlib decoder accepts this depth on this Python")

    def test_recursion_error_in_one_decode_does_not_interrupt_next_line(self):
        nested = '{"surface":"cli","nested":[[0]]}'
        decode = json.loads

        def loads(line, *args, **kwargs):
            if line == nested:
                raise RecursionError("decoder nesting limit")
            return decode(line, *args, **kwargs)

        with patch.object(json, "loads", side_effect=loads):
            self.assert_skipped(nested)

    def test_multiple_failures_accumulate_and_wrapper_returns_survivors(self):
        lines = (
            self.legacy(ms=0),
            self.legacy(ms=-5),
            "",
            self.legacy(ms="NaN"),
            "[",
            "42",
            self.legacy(ms="0.5"),
        )
        records, malformed = self.parse(*lines)
        self.assertEqual(malformed, 4)
        self.assertEqual([record["_line"] for record in records], [1, 7])
        self.assertEqual(self.parse(*lines, with_stats=False), records)


if __name__ == "__main__":
    unittest.main()
