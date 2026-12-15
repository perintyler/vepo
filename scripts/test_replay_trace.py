#!/usr/bin/env python3
"""Unit tests for scripts/replay_trace.py."""

import json
import tempfile
import unittest
from pathlib import Path

import replay_trace


class ReplayTraceTests(unittest.TestCase):
    def test_parse_trace_and_legacy_rg_log(self):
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
                                "ms": 1.25,
                                "args": ["--pcre2", "foo"],
                            }
                        ),
                        "not valid json",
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
            recs = replay_trace.parse_trace_file(p)
            self.assertEqual(len(recs), 3)
            self.assertEqual(recs[0]["surface"], "rg_shim")
            self.assertEqual(recs[1]["surface"], "rg_shim")
            self.assertEqual(recs[1]["reason"], "unsupported_args")
            self.assertEqual(recs[2]["surface"], "cli")

    def test_is_readonly_cli_args(self):
        self.assertTrue(replay_trace.is_readonly_cli_args(["status", "--json"], "status"))
        self.assertTrue(replay_trace.is_readonly_cli_args(["-C", "/tmp/repo", "diff", "d1"], "diff"))
        self.assertTrue(replay_trace.is_readonly_cli_args(["assumptions", "list"], None))
        self.assertTrue(replay_trace.is_readonly_cli_args(["workspace", "list"], None))
        self.assertFalse(replay_trace.is_readonly_cli_args(["run", "d1", "--", "cargo", "test"], "run"))
        self.assertFalse(replay_trace.is_readonly_cli_args(["land", "d1"], "land"))
        self.assertFalse(replay_trace.is_readonly_cli_args(["drop", "d1"], "drop"))

    def test_dedupe_records(self):
        recs = [
            {"surface": "rg_shim", "cwd": "/a", "args": ["-n", "x"], "env": {}},
            {"surface": "rg_shim", "cwd": "/a", "args": ["-n", "x"], "env": {}},
            {"surface": "rg_shim", "cwd": "/a", "args": ["-n", "y"], "env": {}},
            {"surface": "cli", "cwd": "/a", "args": ["status"]},
            {"surface": "cli", "cwd": "/a", "args": ["status"]},
        ]
        out = replay_trace.dedupe_records(recs)
        self.assertEqual(len(out), 3)


if __name__ == "__main__":
    unittest.main()
