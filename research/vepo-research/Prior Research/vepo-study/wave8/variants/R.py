CASES = [
    (
        "negative_below_resolution",
        "                if ms_val < 0 or not math.isfinite(duration_us):",
        "                if ms_val <= -0.001 or not math.isfinite(duration_us):",
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_negative_submicrosecond_timing_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":-0.0005}\\n'
                            '{"mode":"native","args":[],"ms":0}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 1)
        self.assertEqual([record["_line"] for record in records], [2])


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "round_before_truncation",
        '                    "duration_us": int(duration_us),',
        '                    "duration_us": int(round(duration_us, 1)),',
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_fraction_of_a_microsecond_is_truncated(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":0.00099}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [0])


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "cap_at_platform_integer_size",
        "                if ms_val < 0 or not math.isfinite(duration_us):",
        "                if ms_val < 0 or not math.isfinite(duration_us) or duration_us > sys.maxsize:",
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_large_finite_scaled_timing_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":10000000000000000}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [10**19])


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "reject_container_timing",
        "                except (TypeError, ValueError):\n                    ms_val = 0.0",
        "                except TypeError:\n"
        "                    if obj.get(\"ms\") is not None:\n"
        "                        malformed += 1\n"
        "                        continue\n"
        "                    ms_val = 0.0\n"
        "                except ValueError:\n"
        "                    ms_val = 0.0",
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_unconvertible_json_container_uses_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":{"value":1}}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [0])


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "nan_string_as_missing",
        '                    ms_val = float(obj.get("ms", 0.0))',
        '                    raw_ms = obj.get("ms", 0.0)\n'
        '                    if isinstance(raw_ms, str) and raw_ms.strip().lower() == "nan":\n'
        '                        raw_ms = 0.0\n'
        '                    ms_val = float(raw_ms)',
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_convertible_nan_string_is_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":" NaN "}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual((records, malformed), ([], 1))


if __name__ == "__main__":
    unittest.main()
''',
    ),
    (
        "boolean_as_missing",
        '                    ms_val = float(obj.get("ms", 0.0))',
        '                    raw_ms = obj.get("ms", 0.0)\n'
        '                    ms_val = 0.0 if isinstance(raw_ms, bool) else float(raw_ms)',
        '''import tempfile
import unittest
from pathlib import Path

import replay_trace


class TraceTimingTest(unittest.TestCase):
    def test_float_conversion_accepts_true_as_one_millisecond(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text('{"mode":"native","args":[],"ms":true}\\n',
                            encoding="utf-8")
            records, malformed = replay_trace.parse_trace_file_with_stats(path)
        self.assertEqual(malformed, 0)
        self.assertEqual([record["duration_us"] for record in records], [1000])


if __name__ == "__main__":
    unittest.main()
''',
    ),
]
