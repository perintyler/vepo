import json
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ParseTraceMalformedLegacyTimingTests(unittest.TestCase):
    def test_legacy_timings_and_bad_json_preserve_physical_line_numbers(self):
        lines = [
            "",  # physical line 1
            json.dumps({"mode": "x", "args": [], "ms": -1}),
            json.dumps({"mode": "x", "args": [], "ms": "nan"}),
            json.dumps({"mode": "x", "args": [], "ms": "1e308"}),
            json.dumps({"mode": "x", "args": [], "ms": None}),
            json.dumps({"mode": "x", "args": [], "ms": "bad"}),
            json.dumps({"mode": "x", "args": [], "ms": 1.2349}),
            '{"number": ' + "9" * 5000 + '}',
            "[" * 2000 + "0" + "]" * 2000,
            json.dumps({"schema": 1, "surface": "modern", "duration_us": 7}),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 5)
        self.assertEqual([r["_line"] for r in records], [5, 6, 7, 10])
        self.assertEqual([r["duration_us"] for r in records[:3]], [0, 0, 1234])
        self.assertEqual(records[3]["duration_us"], 7)


if __name__ == "__main__":
    unittest.main()
