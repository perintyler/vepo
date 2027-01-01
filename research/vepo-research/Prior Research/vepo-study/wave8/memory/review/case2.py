import json
import sys
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ReplayTraceBoundaryTests(unittest.TestCase):
    def parse(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n", encoding="utf-8")
            return replay_trace.parse_trace_file_with_stats(path)

    def test_legacy_sign_is_checked_before_truncating_to_microseconds(self):
        def legacy(ms):
            return json.dumps({"mode": "native", "args": ["needle"], "ms": ms})

        records, malformed = self.parse([
            legacy("-0.00001"),
            " \t",
            legacy("-0.0"),
            legacy("0.00099"),
            legacy("0.00199"),
            legacy({"value": 12}),
        ])
        self.assertEqual(malformed, 1)
        self.assertEqual(
            [(record["_line"], record["duration_us"]) for record in records],
            [(3, 0), (4, 0), (5, 1), (6, 0)],
        )

    def test_finite_timing_strings_can_overflow_only_after_scaling(self):
        def legacy(ms):
            return json.dumps({"mode": "native", "args": [], "ms": ms})

        modern = {
            "surface": "rg_shim",
            "mode": "native",
            "args": [],
            "ms": "1e306",
            "duration_us": 7,
        }
        records, malformed = self.parse([
            legacy("1e305"),
            legacy("1e306"),
            json.dumps(modern),
        ])
        self.assertEqual(malformed, 1)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["_line"], 1)
        self.assertEqual(records[0]["duration_us"], int(float("1e305") * 1000))
        self.assertEqual(records[1], {**modern, "_line": 3})

    def test_actual_json_integer_limit_does_not_stop_replay(self):
        digit_limit = sys.int_info.str_digits_check_threshold
        saved_limit = sys.get_int_max_str_digits()
        sys.set_int_max_str_digits(digit_limit)
        try:
            records, malformed = self.parse([
                '{"surface":"cli","details":{"count":' + "9" * (digit_limit + 1)
                + "}}",
                "",
                '{"surface":"rg_shim","duration_us":12}',
            ])
        finally:
            sys.set_int_max_str_digits(saved_limit)
        self.assertEqual(malformed, 1)
        self.assertEqual(
            records, [{"surface": "rg_shim", "duration_us": 12, "_line": 3}]
        )
