import json
import sys
import tempfile
import unittest
from pathlib import Path

from replay_trace import parse_trace_file_with_stats


class ReplayTraceTests(unittest.TestCase):
    def test_legacy_timing_and_physical_line_numbers(self):
        def legacy(**fields):
            return json.dumps({"mode": "native", "args": [], **fields})

        rows = [
            legacy(),
            "",
            legacy(ms=None),
            legacy(ms="unconvertible"),
            legacy(ms="1.2349"),
            legacy(ms=-1),
            legacy(ms="-1"),
            legacy(ms=float("nan")),
            legacy(ms="inf"),
            legacy(ms="-Infinity"),
            legacy(ms="1e309"),
            legacy(ms=10**400),
            legacy(ms=1e308),
            json.dumps({"surface": "rg_shim", "mode": "modern", "args": [], "ms": -1, "duration_us": 42}),
        ]
        records, malformed = self.parse(rows)
        self.assertEqual(malformed, 8)
        self.assertEqual([(r["_line"], r["duration_us"]) for r in records],
                         [(1, 0), (3, 0), (4, 0), (5, 1234), (14, 42)])
        self.assertEqual(records[-1]["ms"], -1)

    def test_json_limits_count_as_malformed(self):
        original_limit = sys.get_int_max_str_digits()
        self.addCleanup(sys.set_int_max_str_digits, original_limit)
        sys.set_int_max_str_digits(640)
        depth = sys.getrecursionlimit() + 1
        records, malformed = self.parse([
            '{"number":' + '1' * 641 + '}',
            '{"nested":' + '[' * depth + '0' + ']' * depth + '}',
            '{"surface":"modern"}',
        ])
        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "modern", "_line": 3}])

    def parse(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n")
            return parse_trace_file_with_stats(path)
