import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


class ReplayTraceTimingTests(unittest.TestCase):
    def parse_lines(self, lines):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return parse_trace_file_with_stats(path)

    def test_invalid_legacy_timings_skip_lines_and_keep_physical_numbers(self):
        timings = [
            -0.0001,
            "-0.0001",
            float("nan"),
            "-Infinity",
            "1e999",
            1e306,
            "1e306",
            10**400,
        ]
        legacy = {"mode": "real", "args": ["pattern"]}
        lines = [json.dumps({**legacy, "ms": value}) for value in timings]
        lines[1:1] = ["", json.dumps({**legacy, "ms": 1.2349})]
        lines.append(json.dumps({"surface": "rg_shim", "ms": "Infinity"}))

        records, malformed = self.parse_lines(lines)

        self.assertEqual(malformed, len(timings))
        self.assertEqual(
            records,
            [
                {
                    "schema": 0,
                    "surface": "rg_shim",
                    "args": ["pattern"],
                    "mode": "real",
                    "reason": "unknown",
                    "duration_us": 1234,
                    "env": {},
                    "_line": 3,
                },
                {"surface": "rg_shim", "ms": "Infinity", "_line": len(lines)},
            ],
        )

    def test_legacy_fallback_and_float_conversion(self):
        legacy = {"mode": "real", "args": []}
        entries = [
            legacy,
            {**legacy, "ms": None},
            {**legacy, "ms": "invalid"},
            {**legacy, "ms": []},
            {**legacy, "ms": " 1.2349 "},
        ]

        records, malformed = self.parse_lines([json.dumps(entry) for entry in entries])

        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [0, 0, 0, 0, 1234])

    def test_unparseable_json_integer_and_nesting_skip_only_their_lines(self):
        old_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, old_limit)
        limit = sys.int_info.str_digits_check_threshold
        sys.set_int_max_str_digits(limit)
        digits = "1" * (limit + 1)
        depth = sys.getrecursionlimit() + 1
        lines = [
            '{"value":' + digits + "}",
            '{"value":' + "[" * depth + "0" + "]" * depth + "}",
            '{"surface":"cli","duration_us":50}',
        ]

        records, malformed = self.parse_lines(lines)

        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "cli", "duration_us": 50, "_line": 3}])


if __name__ == "__main__":
    unittest.main()
