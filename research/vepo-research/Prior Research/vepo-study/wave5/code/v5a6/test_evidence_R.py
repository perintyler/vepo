import json
from pathlib import Path
import sys
import tempfile
import unittest

from replay_trace import parse_trace_file_with_stats


class ReplayTraceParsingTest(unittest.TestCase):
    def parse_lines(self, lines):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            return parse_trace_file_with_stats(path)

    def test_legacy_timing_and_modern_records(self):
        legacy = {"mode": "fast", "args": ["pattern"]}
        modern = {"surface": "cli", "duration_us": -7}
        records, malformed = self.parse_lines([
            json.dumps(legacy),
            "",
            *(json.dumps({**legacy, "ms": value}) for value in (
                None, "unknown", [], "1.2349", -0.5, "-0.5",
                float("nan"), "nan", float("inf"), "-inf", "1e309",
                1e308, 10**400,
            )),
            json.dumps(modern),
        ])
        self.assertEqual(malformed, 9)
        self.assertEqual([record["_line"] for record in records], [1, 3, 4, 5, 6, 16])
        self.assertEqual([record["duration_us"] for record in records], [0, 0, 0, 0, 1234, -7])
        self.assertEqual(records[0]["surface"], "rg_shim")
        self.assertEqual(records[-1], {**modern, "_line": 16})

    def test_json_limits_skip_lines(self):
        digit_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, digit_limit)
        sys.set_int_max_str_digits(640)
        depth = sys.getrecursionlimit() + 1
        records, malformed = self.parse_lines([
            '{"value":' + "9" * 641 + "}",
            '{"value":' + "[" * depth + "0" + "]" * depth + "}",
            "",
            '{"surface":"cli","duration_us":12}',
        ])
        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "cli", "duration_us": 12, "_line": 4}])


if __name__ == "__main__":
    unittest.main()
