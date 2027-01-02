"""Regression tests for shared-compute benchmark evidence. No Git or Vepo commands."""

from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "shared_compute_bench", Path(__file__).with_name("bench-shared-compute.py")
)
bench = importlib.util.module_from_spec(spec)
with patch.dict(sys.modules, {spec.name: bench}), patch.dict(os.environ):
    spec.loader.exec_module(bench)


CANDIDATES = ["good", "bad"]
STEPS = ["build", "test"]


def step(name, status, code=0):
    return {"step_name": name, "status": status, "exit_code": code}


def report():
    return {
        "reports": {
            "good": [step("build", "CacheHit"), step("test", "Executed")],
            "bad": [step("build", "Executed", 1), step("test", "SkippedFailedDep", -1)],
        },
        "executed_count": 2,
        "cache_hit_count": 1,
        "coalesced_count": 0,
        "early_cutoff_count": 0,
        "failed_count": 2,
        "total_cpu_ms": 5,
        "total_wall_ms": 8,
    }


def parse(raw, candidates=CANDIDATES, steps=STEPS):
    return bench.parse_batch_report(raw, candidates, expected_steps=steps)


class BatchReport(unittest.TestCase):
    def test_complete_report_distinguishes_failed_candidate_from_failed_invocation(self):
        parsed = parse(report())
        self.assertTrue(parsed["results"]["good"].passed)
        self.assertFalse(parsed["results"]["bad"].passed)
        self.assertEqual(parsed["results"]["bad"].task_exit_codes, {"build": 1, "test": -1})
        self.assertEqual(parsed["tasks_executed"], 2)
        self.assertEqual(parsed["cache_hits"], 1)

    def test_inflight_failure_and_successful_reuse_are_counted_separately(self):
        raw = report()
        raw["reports"]["good"] = [step("build", "BatchHit"), step("test", "EarlyCutoff")]
        raw["reports"]["bad"][0] = step("build", "InflightCoalesced", 1)
        raw.update(executed_count=0, coalesced_count=1, early_cutoff_count=1)
        parsed = parse(raw)
        self.assertFalse(parsed["results"]["bad"].passed)
        self.assertEqual(parsed["cache_hits"], 1)
        self.assertEqual(parsed["singleflight_hits"], 1)
        self.assertEqual(parsed["early_cutoffs"], 1)

    def test_requested_candidates_and_steps_must_be_exact(self):
        for candidates in [["good"], CANDIDATES + ["missing"], CANDIDATES + ["good"]]:
            with self.subTest(candidates=candidates), self.assertRaises(ValueError):
                parse(report(), candidates=candidates)
        for steps in [["build"], STEPS + ["missing"], STEPS + ["build"]]:
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                parse(report(), steps=steps)

    def test_empty_or_duplicate_reports_cannot_be_counted_as_successful(self):
        for rows in [None, [], {}, [step("build", "CacheHit"), step("build", "Executed")]]:
            raw = report()
            raw["reports"]["good"] = rows
            if not rows:
                raw.update(cache_hit_count=0, executed_count=1)
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                parse(raw)

    def test_incomplete_one_candidate_with_consistent_counts(self):
        raw = report()
        raw["reports"]["good"].pop()
        raw["executed_count"] -= 1
        with self.assertRaises(ValueError):
            parse(raw)

    def test_status_and_exit_code_must_agree(self):
        for status, code in [
            ("Unknown", 0), ("CacheHit", 1), ("BatchHit", 1), ("EarlyCutoff", 1),
            ("SkippedFailedDep", 0), ("SkippedFailedDep", 1),
            ("CacheHit", False), ("CacheHit", "0"), ("CacheHit", 0.0),
        ]:
            raw = report()
            raw["reports"]["good"][0] = step("build", status, code)
            raw["failed_count"] += int(code == 1)
            if status in ("EarlyCutoff", "SkippedFailedDep"):
                raw.update(cache_hit_count=0, early_cutoff_count=int(status == "EarlyCutoff"))
            with self.subTest(status=status, code=code), self.assertRaises(ValueError):
                parse(raw)

    def test_counters_are_required_nonnegative_integers_matching_rows(self):
        for key in (k for k in report() if k.endswith("_count")):
            raw = report()
            del raw[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                parse(raw)
            for invalid in [-1, False, str(report()[key]), report()[key] + 1]:
                with self.subTest(key=key, invalid=invalid), self.assertRaises(ValueError):
                    parse({**report(), key: invalid})
        for key in ("total_cpu_ms", "total_wall_ms"):
            for invalid in [-1, True, 1.5]:
                with self.subTest(key=key, invalid=invalid), self.assertRaises(ValueError):
                    parse({**report(), key: invalid})


class BatchInvocation(unittest.TestCase):
    def invoke(self, code, stdout, steps=STEPS):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            plan = {"steps": [{"name": name} for name in steps]}
            (repo / "plan.json").write_text(json.dumps(plan))
            result = subprocess.CompletedProcess([], code, stdout, b"")
            with patch.object(bench.subprocess, "run", return_value=result):
                return bench.run_vepo_compute_batch(
                    repo, Path("vepo"), CANDIDATES, "plan.json", 1, {}
                )

    def test_cli_failure_invalidates_otherwise_complete_report(self):
        payload = json.dumps(report()).encode()
        self.assertFalse(self.invoke(0, payload)["results"]["bad"].passed)
        with self.assertRaises(RuntimeError):
            self.invoke(1, payload)
        duplicate = b'{"reports": {}, ' + payload[1:]
        for malformed in [b"{", b"warning\n" + payload, duplicate]:
            with self.subTest(stdout=malformed), self.assertRaises(RuntimeError):
                self.invoke(0, malformed)
        with self.assertRaises(ValueError):
            self.invoke(0, payload, STEPS + ["publish"])


class ArtifactOwnership(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.core = self.artifact("a" * 64, "core/dist/bundle.json", b"{}")
        self.sdk = self.artifact("b" * 64, "sdk/dist/sdk_compiled.py", b"x = 1\n")

    def artifact(self, digest, name, content):
        root = self.repo / ".vepo/compute/artifacts" / digest
        path = root / "files" / name
        path.parent.mkdir(parents=True)
        path.write_bytes(content)
        entry = {
            "rel_path": name, "kind": "file", "size": len(content),
            "executable": False, "blake3": "0" * 64, "link_target": None,
        }
        (root / "manifest.json").write_text(json.dumps({"digest": digest, "entries": [entry]}))
        return digest

    def collect(self, core, sdk, app=None):
        outputs = {"core:build": ["core/dist"], "sdk:build": ["sdk/dist"], "app:test_app": []}
        rows = [
            {**step(name, "Executed"), "artifact_digest": digest}
            for name, digest in zip(outputs, (core, sdk, app))
        ]
        raw = {
            "reports": {"cand-01": rows}, "executed_count": len(rows),
            "cache_hit_count": 0, "coalesced_count": 0, "early_cutoff_count": 0, "failed_count": 0,
        }
        parsed = bench.parse_batch_report(
            raw, ["cand-01"], expected_steps=list(outputs), expected_outputs=outputs,
            repo=self.repo, collect_hashes=True,
        )
        return parsed["results"]["cand-01"]

    def test_each_output_step_must_own_its_artifact(self):
        valid = self.collect(self.core, self.sdk)
        self.assertFalse(valid.artifact_errors)
        self.assertEqual(set(valid.artifact_hashes), {"core/dist/bundle.json", "sdk/dist/sdk_compiled.py"})
        # Swapping the digests preserves the combined file set and every hash.
        self.assertTrue(self.collect(self.sdk, self.core).artifact_errors)

    def test_missing_artifact_on_output_step(self):
        for missing in (None, "c" * 64):
            with self.subTest(digest=missing):
                self.assertTrue(self.collect(missing, self.sdk).artifact_errors)

    def test_no_output_step_cannot_claim_a_build_artifact(self):
        self.assertTrue(self.collect(self.core, self.sdk, self.core).artifact_errors)


class GitCacheSelection(unittest.TestCase):
    def test_only_git_diff_exit_one_means_changed(self):
        def unchanged(code):
            proc = subprocess.CompletedProcess([], code, b"", b"")
            with patch.object(bench.subprocess, "run", return_value=proc):
                return bench.git_path_unchanged(Path("."), "main", "cand-01", "core/", {})

        self.assertIs(unchanged(0), True)
        self.assertIs(unchanged(1), False)
        with self.assertRaises(RuntimeError):
            unchanged(2)


class Repetition(unittest.TestCase):
    def test_matching_false_verdicts_do_not_override_expected_failure(self):
        plan = bench.STANDARD_COMPUTE_PLAN
        exits = {s["name"]: 0 for s in plan["steps"]}
        wrong = {"results": {"cand-09": bench.CandidateRunResult("cand-09", True, exits)}}
        with self.assertRaises(ValueError):
            bench.verify_runs(["cand-09"], plan, git=wrong, vepo=wrong)

    def test_incorrect_second_warm_reverification_invalidates_scenario(self):
        def result(name, passed=True):
            exits = {s["name"]: 0 for s in bench.STANDARD_COMPUTE_PLAN["steps"]}
            if not passed:
                exits["app:test_app"] = 1
            return {
                "wall_ms": 2, "cpu_ms": 1, "reported_cpu_ms": 1,
                "singleflight_hits": 0, "cache_hits": 0,
                "results": {name: bench.CandidateRunResult(name, passed, exits)},
            }

        good = result("cand-01")
        marginal = result("cand-marginal")
        wrong = result("cand-01", False)
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()), patch.multiple(
            bench,
            run_git_worktree_fresh=lambda *a, **k: good,
            run_git_worktree_warm=lambda *a, **k: good,
            run_git_worktree_manual_cache=lambda repo, names, *a, **k: result(names[0]),
        ), patch.object(
            bench, "run_vepo_compute_batch",
            side_effect=[good, good, marginal, good, wrong, marginal],
        ) as batch:
            with self.assertRaisesRegex(ValueError, "vepo_warm cand-01"):
                bench.run_scenario_2_competing(
                    Path(tmp), Path("vepo"), {}, ["cand-01"],
                    {"cand-01": True, "cand-marginal": True}, [1], 1, 2
                )
            self.assertGreaterEqual(batch.call_count, 5)


if __name__ == "__main__":
    unittest.main()
