import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


class TraceParsingBoundaries(unittest.TestCase):
    def parse_lines(self, *lines):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return parse_trace_file_with_stats(path)

    def test_milliseconds_validated_before_integer_truncation(self):
        def legacy(value):
            return json.dumps(dict(mode="native", args=["needle"], ms=value))

        records, malformed = self.parse_lines(
            legacy(-0.0001),
            legacy("-0.0001"),
            legacy(0.0001),
            legacy(" -0.0 "),
            legacy(" 1e-2 "),
            legacy("1e306"),
            legacy({}),
            legacy([]),
            legacy(float(2**72)),
        )
        self.assertEqual(malformed, 3)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, 0), (4, 0), (5, 10), (7, 0), (8, 0), (9, 2**72 * 1000)],
        )

    def test_actual_json_decoder_limits_and_recovery(self):
        digit_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, digit_limit)
        sys.set_int_max_str_digits(sys.int_info.str_digits_check_threshold)
        huge = "9" * (sys.get_int_max_str_digits() + 1)
        depth = sys.getrecursionlimit() + 10
        nested = "[" * depth + "0" + "]" * depth
        modern = dict(surface="rg_shim", mode="native", ms="1e306",
                      args=["a"], duration_us=123)
        lines = (
            '{"mode":"native","args":[],"ms":' + huge + "}",
            "",
            '{"mode":"native","args":[],"extra":' + nested + "}",
            "  ",
            json.dumps(modern),
            '{"mode":"native","args":["b"],"ms":2}',
        )
        records, malformed = self.parse_lines(*lines)
        self.assertEqual(malformed, 2)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0], dict(modern, _line=5))
        self.assertEqual(records[1]["_line"], 6)
        self.assertEqual(records[1]["duration_us"], 2000)
