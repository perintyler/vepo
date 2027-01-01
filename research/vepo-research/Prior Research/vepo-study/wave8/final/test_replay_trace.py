#!/usr/bin/env python3
"""Unit tests for scripts/replay_trace.py."""

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import replay_trace


def _write_exec_script(path: Path, body: str) -> str:
    path.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


class ReplayTraceTests(unittest.TestCase):
    def test_parse_trace_and_legacy_rg_log_and_malformed_count(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "trace.jsonl"
            p.write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "schema": 1,
                                "surface": "rg_shim",
                                "args": ["-n", "foo"],
                                "mode": "fast_path",
                                "reason": "ok",
                                "duration_us": 500,
                            }
                        ),
                        json.dumps(
                            {
                                "mode": "fallback",
                                "reason": "unsupported_args",
                                "ms": None,
                                "args": ["--pcre2", "foo"],
                            }
                        ),
                        "not valid json",
                        "42",
                        json.dumps(
                            {
                                "schema": 1,
                                "surface": "cli",
                                "args": ["status", "--json"],
                                "command": "status",
                                "exit_code": 0,
                                "duration_us": 1000,
                            }
                        ),
                    ]
                )
                + "\n"
            )
            recs, malformed = replay_trace.parse_trace_file_with_stats(p)
            self.assertEqual(len(recs), 3)
            self.assertEqual(malformed, 2)
            self.assertEqual(recs[0]["surface"], "rg_shim")
            self.assertEqual(recs[1]["surface"], "rg_shim")
            self.assertEqual(recs[1]["duration_us"], 0)
            self.assertEqual(recs[2]["surface"], "cli")

    def test_is_readonly_cli_args(self):
        self.assertTrue(replay_trace.is_readonly_cli_args(["status", "--json"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["-C", "/tmp/repo", "diff", "d1"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["assumptions", "list"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["workspace", "list"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["slot", "ls"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["lease", "ls"]))
        self.assertTrue(replay_trace.is_readonly_cli_args(["doctor"]))
        self.assertFalse(replay_trace.is_readonly_cli_args(["assumptions", "drop", "a1"]))
        self.assertFalse(replay_trace.is_readonly_cli_args(["run", "d1", "--", "cargo", "test"]))
        self.assertFalse(replay_trace.is_readonly_cli_args(["land", "d1"]))
        self.assertFalse(replay_trace.is_readonly_cli_args(["drop", "d1"]))
        # Must not trust mismatched `command` field over actual `args`.
        self.assertFalse(replay_trace.is_readonly_cli_args(["drop", "d1"], "status"))

    def test_is_readonly_mcp_call_blocks_mutating_assumptions_and_truncated(self):
        self.assertTrue(replay_trace.is_readonly_mcp_call("vepo_grep", {"pattern": "x"}))
        self.assertTrue(replay_trace.is_readonly_mcp_call("vepo_delta_list", {}))
        self.assertTrue(
            replay_trace.is_readonly_mcp_call("vepo_assumptions", {"action": "list"})
        )
        self.assertFalse(
            replay_trace.is_readonly_mcp_call("vepo_assumptions", {"action": "drop", "id": "1"})
        )
        self.assertFalse(
            replay_trace.is_readonly_mcp_call("vepo_assumptions", {"action": "ack", "id": "1"})
        )
        self.assertFalse(replay_trace.is_readonly_mcp_call("vepo_assumptions", {}))
        self.assertFalse(replay_trace.is_readonly_mcp_call("vepo_edit", {"path": "a.rs"}))
        self.assertFalse(
            replay_trace.is_readonly_mcp_call("vepo_read", {"_truncated": True, "bytes": 99999})
        )

    def test_dedupe_records_preserves_distinct_env(self):
        recs = [
            {"surface": "rg_shim", "cwd": "/a", "args": ["-n", "x"], "env": {}},
            {"surface": "rg_shim", "cwd": "/a", "args": ["-n", "x"], "env": {}},
            {"surface": "cli", "cwd": "/a", "args": ["status"], "env": {"VEPO_DELTA": "d1"}},
            {"surface": "cli", "cwd": "/a", "args": ["status"], "env": {"VEPO_DELTA": "d2"}},
            {"surface": "cli", "cwd": "/a", "args": ["status"], "env": {"VEPO_DELTA": "d1"}},
            {
                "surface": "mcp",
                "repo_root": "/a",
                "tool": "vepo_read",
                "arguments": {"path": "x"},
                "env": {"VEPO_TASK": "t1"},
            },
            {
                "surface": "mcp",
                "repo_root": "/a",
                "tool": "vepo_read",
                "arguments": {"path": "x"},
                "env": {"VEPO_TASK": "t2"},
            },
        ]
        out = replay_trace.dedupe_records(recs)
        self.assertEqual(len(out), 5)

    def test_has_rg_context_flags_and_resolve_rg_cwd(self):
        self.assertTrue(replay_trace.has_rg_context_flags(["-C", "2", "foo"]))
        self.assertTrue(replay_trace.has_rg_context_flags(["-nA3", "foo"]))
        self.assertTrue(replay_trace.has_rg_context_flags(["--after-context=2", "foo"]))
        self.assertFalse(replay_trace.has_rg_context_flags(["-n", "foo", "--", "-C"]))

        with tempfile.TemporaryDirectory() as td:
            slot = Path(td) / "slot-new"
            sub = slot / "crates" / "foo"
            sub.mkdir(parents=True)
            rec = {
                "cwd": "/old/slot-0/crates/foo",
                "env": {"VEPO_SLOT_DIR": "/old/slot-0"},
            }
            resolved = replay_trace.resolve_rg_cwd(rec, workdir=None, slot_dir=str(slot))
            self.assertEqual(resolved, str(sub))

    def test_cli_replay_detects_stdout_mismatch_even_when_exit_codes_match(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            base_bin = _write_exec_script(td_path / "base.py", 'print("hello")\n')
            cand_bin = _write_exec_script(td_path / "cand.py", 'print("goodbye")\n')
            recs = [
                {
                    "_line": 1,
                    "surface": "cli",
                    "args": ["status"],
                    "cwd": td,
                    "exit_code": 0,
                    "env": {},
                }
            ]
            res = replay_trace.replay_cli_records(
                recs,
                candidate_bin=cand_bin,
                baseline_bin=base_bin,
                workdir=td,
                allow_mutating=False,
                timeout_s=5.0,
            )
            self.assertEqual(res["matched"], 0)
            self.assertEqual(res["mismatched"], 1)

    def test_mcp_replay_flags_crashed_server_even_when_recorded_ok_is_false(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            # Crashing MCP server: exits immediately without answering.
            crash_bin = _write_exec_script(td_path / "crash_mcp.py", "import sys; sys.exit(1)\n")
            recs = [
                {
                    "_line": 1,
                    "surface": "mcp",
                    "repo_root": td,
                    "tool": "vepo_read",
                    "arguments": {"path": "missing.rs"},
                    "ok": False,
                    "env": {},
                }
            ]
            res = replay_trace.replay_mcp_records(
                recs,
                candidate_bin=crash_bin,
                baseline_bin=None,
                workdir=td,
                allow_mutating=False,
                timeout_s=2.0,
            )
            self.assertEqual(res["matched"], 0)
            self.assertEqual(res["mismatched"], 1)
            self.assertIn("candidate_init_eof", res["mismatches"][0]["reason"])

    def test_mcp_replay_handles_timeout_and_non_json_stdout(self):
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            bad_json_bin = _write_exec_script(
                td_path / "bad_json_mcp.py",
                (
                    "import json, sys\n"
                    "sys.stdin.readline()\n"
                    'print(json.dumps({"jsonrpc":"2.0","id":1,"result":{}}), flush=True)\n'
                    "sys.stdin.readline()\n"
                    'print("NOT VALID JSON", flush=True)\n'
                ),
            )
            recs = [
                {
                    "_line": 1,
                    "surface": "mcp",
                    "repo_root": td,
                    "tool": "vepo_grep",
                    "arguments": {"pattern": "foo"},
                    "ok": True,
                    "env": {},
                }
            ]
            res = replay_trace.replay_mcp_records(
                recs,
                candidate_bin=bad_json_bin,
                baseline_bin=None,
                workdir=td,
                allow_mutating=False,
                timeout_s=2.0,
            )
            self.assertEqual(res["mismatched"], 1)
            self.assertIn("invalid_json_rpc", res["mismatches"][0]["reason"])

            hang_bin = _write_exec_script(
                td_path / "hang_mcp.py",
                "import time; time.sleep(30)\n",
            )
            res_hang = replay_trace.replay_mcp_records(
                recs,
                candidate_bin=hang_bin,
                baseline_bin=None,
                workdir=td,
                allow_mutating=False,
                timeout_s=0.3,
            )
            self.assertEqual(res_hang["mismatched"], 1)
            self.assertIn("init_timeout", res_hang["mismatches"][0]["reason"])


class TraceTimingTests(unittest.TestCase):
    def test_legacy_conversion_boundaries(self):
        values = [-0.0005, 0.00099, 10**16, {"value": 1}, " NaN ", True]
        rows = [json.dumps({"mode": "native", "args": [], "ms": ms}) for ms in values]
        records, malformed = self.parse(rows)
        self.assertEqual(malformed, 2)
        self.assertEqual(
            [(r["_line"], r["duration_us"]) for r in records],
            [(2, 0), (3, 10**19), (4, 0), (6, 1000)],
        )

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

    def test_json_decoder_limits_count_as_malformed(self):
        # The decoder's actual nesting and digit limits vary by interpreter.
        decode = json.loads

        def limited_decode(line):
            if line == "deep":
                raise RecursionError("nesting limit")
            if line == "long":
                raise ValueError("digit limit")
            return decode(line)

        with patch.object(json, "loads", side_effect=limited_decode):
            records, malformed = self.parse(["long", "deep", '{"surface":"modern"}'])
        self.assertEqual(malformed, 2)
        self.assertEqual(records, [{"surface": "modern", "_line": 3}])

    def parse(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            path.write_text("\n".join(rows) + "\n")
            return replay_trace.parse_trace_file_with_stats(path)


if __name__ == "__main__":
    unittest.main()
