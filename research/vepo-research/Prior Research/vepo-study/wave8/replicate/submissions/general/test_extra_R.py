import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


def legacy(ms_expression):
    return '{"mode":"native","args":["needle"],"ms":' + ms_expression + '}'


class ReplayTraceBoundaryTests(unittest.TestCase):
    def parse(self, lines):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(lines), encoding="utf-8")
            return parse_trace_file_with_stats(path)

    def test_values_that_only_truncate_or_overflow_after_conversion(self):
        records, malformed = self.parse([
            legacy("-0.00001"),            # Would truncate to zero.
            legacy('"-0.00001"'),
            legacy("0.00099"),
            legacy(' " 2.5e-3 " '),
            legacy("-0.0"),
            legacy('"1e307"'),             # Finite before scaling.
            legacy("1e999"),               # Nonfinite without JSON extensions.
            legacy("-1e999"),
            legacy('{"raw":5}'),           # Unconvertible legacy value.
            '{"surface":"mcp","ms":-4,"duration_us":75}',
        ])
        self.assertEqual(malformed, 5)
        self.assertEqual(
            [(r["_line"], r["duration_us"]) for r in records],
            [(3, 0), (4, 2), (5, 0), (9, 0), (10, 75)],
        )
        self.assertEqual(records[-1]["ms"], -4)

    def test_actual_decoder_limits_and_last_record_without_newline(self):
        old_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, old_limit)
        limit = sys.int_info.str_digits_check_threshold
        sys.set_int_max_str_digits(limit)
        digits = "9" * (limit + 1)
        depth = sys.getrecursionlimit() + 20
        deep_payload = "[" * depth + "0" + "]" * depth
        records, malformed = self.parse([
            json.dumps({"surface": "cli", "args": ["status"], "_line": 99}),
            '{"surface":"cli","duration_us":' + digits + '}',
            " \t ",
            '{"surface":"cli","payload":' + deep_payload + '}',
            legacy("1.0009"),
        ])
        self.assertEqual(malformed, 2)
        self.assertEqual([r["_line"] for r in records], [1, 5])
        self.assertEqual(records[0]["args"], ["status"])
        self.assertEqual(records[1]["duration_us"], 1000)
