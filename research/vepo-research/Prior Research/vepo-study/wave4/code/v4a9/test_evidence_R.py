import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


class TraceEvidence(unittest.TestCase):
    def test_legacy_timing_skips_invalid_numbers_but_keeps_fallbacks(self):
        earlier = [
            '{"mode":"fast_path","args":[]}',
            "",
            *[
                json.dumps({"mode": "fast_path", "args": [], "ms": value})
                for value in (None, "not a timing", [], "1.2349", 0)
            ],
        ]
        invalid = [
            json.dumps({"mode": "fast_path", "args": [], "ms": value})
            for value in (-1, "-0.0001", float("inf"), float("nan"), "NaN", "1e999", 1e306, 10**400)
        ]
        modern = {"surface": "rg_shim", "duration_us": 14, "ms": "NaN"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join([*earlier, *invalid, json.dumps(modern)]) + "\n", encoding="utf-8")
            records, malformed = parse_trace_file_with_stats(path)

        self.assertEqual(malformed, len(invalid))
        self.assertEqual([r["duration_us"] for r in records], [0, 0, 0, 0, 1234, 0, 14])
        self.assertEqual([r["_line"] for r in records], [1, 3, 4, 5, 6, 7, 16])
        self.assertEqual(records[-1], dict(modern, _line=16))

    def test_json_digit_and_nesting_limits_only_reject_their_lines(self):
        old_limit = sys.get_int_max_str_digits()
        digit_limit = sys.int_info.str_digits_check_threshold
        depth = sys.getrecursionlimit() + 1
        lines = [
            '{"value":' + "1" * (digit_limit + 1) + "}",
            '{"value":' + "[" * depth + "0" + "]" * depth + "}",
            '{"surface":"cli"}',
        ]

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            try:
                sys.set_int_max_str_digits(digit_limit)
                records, malformed = parse_trace_file_with_stats(path)
            finally:
                sys.set_int_max_str_digits(old_limit)

        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "cli", "_line": 3}])


if __name__ == "__main__":
    unittest.main()
