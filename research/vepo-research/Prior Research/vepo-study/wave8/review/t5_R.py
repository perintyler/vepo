import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


def legacy(ms):
    return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})


class ReplayTraceRegressionTests(unittest.TestCase):
    def parse_rows(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return parse_trace_file_with_stats(path)

    def test_versions_keep_distinct_timing_rules_in_one_file(self):
        huge_finite_ms = 1e305
        modern = {
            "surface": "rg_shim", "schema": 1, "duration_us": 7,
            "mode": "native", "args": [], "ms": "-Infinity", "_line": 99,
        }
        records, malformed = self.parse_rows([
            legacy("-0.0"),
            legacy(-0.0001),
            "  ",
            legacy({"unexpected": 5}),
            legacy(huge_finite_ms),
            legacy("1e306"),
            json.dumps(modern),
            legacy(" \t+1.953125e-1 "),
        ])
        self.assertEqual(malformed, 2)
        self.assertEqual([(row["_line"], row["duration_us"]) for row in records],
                         [(1, 0), (4, 0), (5, int(huge_finite_ms * 1000)),
                          (7, 7), (8, 195)])
        self.assertEqual(records[-2], dict(modern, _line=7))

    def test_real_decoder_limits_are_local_to_the_invalid_record(self):
        original_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, original_limit)
        digit_limit = sys.int_info.str_digits_check_threshold
        sys.set_int_max_str_digits(digit_limit)
        too_many_digits = "9" * (digit_limit + 1)
        depth = sys.getrecursionlimit() + 10
        too_deep = "[" * depth + "0" + "]" * depth
        records, malformed = self.parse_rows([
            '{"surface":"cli","payload":' + too_many_digits + '}',
            '{"surface":"cli","payload":[[0]]}',
            '{"surface":"cli","payload":' + too_deep + '}',
            "",
            legacy(0.25),
        ])
        self.assertEqual(malformed, 2)
        self.assertEqual(records[0], {"surface": "cli", "payload": [[0]], "_line": 2})
        self.assertEqual([(row["_line"], row["duration_us"]) for row in records[1:]],
                         [(5, 250)])
