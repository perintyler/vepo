"""Focused evidence for malformed and overflowing legacy trace timings."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class LegacyTimingTests(unittest.TestCase):
    def test_invalid_legacy_timing_is_skipped_and_line_numbers_are_physical(self):
        rows = [
            json.dumps({"mode": "fast", "args": [], "ms": -1}),
            json.dumps({"mode": "fast", "args": [], "ms": "nan"}),
            json.dumps({"mode": "fast", "args": [], "ms": "inf"}),
            json.dumps({"mode": "fast", "args": [], "ms": 1e308}),
            json.dumps({"mode": "fast", "args": [], "ms": "not-a-number"}),
            json.dumps({"mode": "fast", "args": [], "ms": None}),
            json.dumps({"surface": "cli", "duration_us": 7}),
        ]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)

        self.assertEqual(malformed, 4)
        self.assertEqual([r["_line"] for r in records], [5, 6, 7])
        self.assertEqual([r["duration_us"] for r in records[:2]], [0, 0])

    def test_json_integer_digit_limit_and_nesting_count_as_malformed(self):
        huge_int = "9" * (sys.get_int_max_str_digits() + 1)
        nested = "[" * 2000 + "0" + "]" * 2000
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "trace.jsonl"
            path.write_text(huge_int + "\n" + nested + "\n{}\n", encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)

        self.assertEqual(malformed, 2)
        self.assertEqual(records[0]["_line"], 3)


if __name__ == "__main__":
    unittest.main()
