"""Run with python3 scripts/test_audit_workflow_bench.py."""

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import audit_workflow_bench as audit
import git_workflow_bench as bench


def report():
    fx = bench.FIXTURES["requests"]
    version = "vepo 0.1.0 (abc1234, clean)"
    meta = {
        "tier": "proof", "measured_tools": "all", "slot_focus": False, "iterations": 7, "warmup": 1,
        "harness_version": bench.HARNESS_VERSION, "uptime_end": "finished",
        "tools": {"git": "git version 2.54", "vepo": version, "jj": "jj 0.48", "worktrunk": "wt 0.84"},
        "binary": {"version": version, "revision": "abc1234", "dirty": False, "sha256": "a" * 64},
        "fixtures": {"requests": {"url": fx.url, "pinned": True, "commit": fx.commit, "head": fx.commit}},
        "load": {"cpus": 4, "start": {"loadavg": [1]}, "end": {"loadavg": [2]},
                 "noisy": False, "noisy_reasons": []},
        "tool_order": {},
    }
    rows = []
    for scenario, label, tools in [
        ("start-edit", "start+edit", ["git (single checkout)", "git worktree", "jj", "vepo"]),
        ("open1", "open 1", ["git worktree", "Worktrunk", "vepo slot (cold pool)",
                             "vepo slot (warm pool)", "vepo new (no directory)"]),
    ]:
        cases = bench.add_noise_controls([bench.Case(label, tool, dict, list, None, None) for tool in tools])
        meta["tool_order"]["requests/" + scenario] = [
            {"warmup": i == 0, "order": [cases[k].tool for k in bench.round_order(len(cases), i)]}
            for i in range(8)
        ]
        for case in cases:
            case.samples = list(range(1, 8))
            rows.append(dict(bench.summarize(case), repo=fx.name))
    return {"meta": meta, "results": rows}


class AuditTests(unittest.TestCase):
    def check(self, data, pins=()):
        audit.audit(data, ["requests"], ["start-edit", "open1"], pins)

    def test_complete_and_explicit_pin(self):
        data = report()
        self.check(data)
        data["meta"]["fixtures"]["requests"]["commit"] = "f" * 40
        with self.assertRaisesRegex(ValueError, "fixture pin"):
            self.check(data)
        self.check(data, ["requests=" + "f" * 40])

    def test_skipped_tool_even_when_absent_from_all_rounds(self):
        for missing in ("jj", "Worktrunk", "vepo slot (warm pool)", "git worktree", "vepo"):
            with self.subTest(missing=missing):
                data = report()
                data["results"] = [r for r in data["results"] if r["tool"] != missing]
                for rounds in data["meta"]["tool_order"].values():
                    for entry in rounds:
                        entry["order"] = [t for t in entry["order"] if t != missing]
                with self.assertRaisesRegex(ValueError, "missing row"):
                    self.check(data)

    def test_incomplete_round(self):
        data = report()
        data["meta"]["tool_order"]["requests/open1"][-1]["order"].pop()
        with self.assertRaisesRegex(ValueError, "round"):
            self.check(data)

    def test_incomplete_or_inconsistent_rows(self):
        for key, value in [("n", 6), ("n", 7.0), ("failures", ["teardown failed"]), ("stored", {}),
                           ("median_ms", float("nan")), ("p95_ms", 4), ("quiet_timeouts", 1), ("na", "skip")]:
            with self.subTest(key=key):
                data = report()
                data["results"][0][key] = value
                with self.assertRaises(ValueError):
                    self.check(data)
        data = report()
        data["results"].append(data["results"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.check(data)

    def test_unpublishable_metadata(self):
        for path, value in [
            ("warmup", 0), ("iterations", 2), ("tier", "compare"), ("slot_focus", True),
            ("binary.dirty", True), ("binary.dirty", None), ("binary.revision", "unknown"),
            ("binary.sha256", None), ("load.noisy", True), ("load.start.loadavg", [3]),
            ("load.end", None), ("fixtures.requests.commit", "abc1234"),
            ("fixtures.requests.head", "unknown"), ("fixtures.requests.pinned", False),
            ("fixtures.requests.url", "another repository"),
        ]:
            with self.subTest(path=path):
                data = report()
                obj = data["meta"]
                *parents, key = path.split(".")
                for parent in parents:
                    obj = obj[parent]
                obj[key] = value
                with self.assertRaises(ValueError):
                    self.check(data)

    def test_cli_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "results.json"
            args = [str(path), "--repos", "requests", "--scenarios", "start-edit,open1"]
            for text in ("{", "{}", "null", json.dumps({"partial": True, "meta": {}})):
                path.write_text(text)
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(audit.main(args), 1)
                self.assertIn("EXPLORATORY ONLY", err.getvalue())
            path.write_text(json.dumps(report()))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(args), 0)


if __name__ == "__main__":
    unittest.main()
