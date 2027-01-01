"""Additional coverage for trace timing and JSON decoder boundaries."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ReplayTraceBoundaryTests(unittest.TestCase):
    def parse(self, rows):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    def test_legacy_timing_boundaries(self):
        def legacy(ms):
            return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

        records, malformed = self.parse([
            legacy(-0.00001),
            legacy("-0.00001"),
            legacy("-0.0"),
            legacy(0.00099),
            legacy(" +2.5009e-1 "),
            legacy({"value": 12}),
            legacy([12]),
            legacy("1e305"),
            legacy("1e306"),
            "  ",
            legacy(2),
        ])

        self.assertEqual(malformed, 3)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, 0), (4, 0), (5, 250), (6, 0), (7, 0),
             (8, int(1e305 * 1000)), (11, 2000)],
        )

    def test_numeric_and_nested_decoder_limits_recover_on_next_line(self):
        previous_limit = sys.get_int_max_str_digits()
        digit_limit = sys.int_info.str_digits_check_threshold
        modern = {
            "surface": "rg_shim", "mode": "native", "args": ["needle"],
            "ms": "1e306", "duration_us": 27, "extra": {"nested": [[0]]},
        }
        depth = sys.getrecursionlimit() + 10
        try:
            sys.set_int_max_str_digits(digit_limit)
            records, malformed = self.parse([
                '{"surface":"rg_shim","extra":' + "9" * (digit_limit + 1) + "}",
                json.dumps(modern),
                '{"surface":"rg_shim","extra":' + "[" * depth + "0" + "]" * depth + "}",
                "",
                '{"mode":"native","args":[],"ms":0.012}',
            ])
        finally:
            sys.set_int_max_str_digits(previous_limit)

        self.assertEqual(malformed, 2)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0], {**modern, "_line": 2})
        self.assertEqual(records[1]["_line"], 5)
        self.assertEqual(records[1]["duration_us"], 12)
