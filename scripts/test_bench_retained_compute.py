"""Regression checks for the retained compute diagnostic."""

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import bench_retained_compute as bench


class Reports(unittest.TestCase):
    def setUp(self):
        self.pins = {"a": "a" * 64, "b": "b" * 64}
        self.html = b"/*DATA*/"
        self.contents = [b"first", b"second"]
        self.report = dict(reports={}, executed_count=3, cache_hit_count=1,
                           coalesced_count=0, failed_count=0, early_cutoff_count=0)
        for i, (name, pin) in enumerate(self.pins.items()):
            def row(step, raw, value, recipe, inputs, key, status="Executed"):
                return dict(step_name=step, delta_id=pin, status=status, exit_code=0, stderr="",
                            stdout=json.dumps([hashlib.sha256(raw).hexdigest(), value]),
                            recipe_digest=recipe * 64, input_digest=inputs * 64, compute_key=key * 64)
            self.report["reports"][name] = [
                row("common", self.html, "template", "1", "2", "3", "BatchHit" if i else "Executed"),
                row("changed", self.contents[i], i + 17, "4", "56"[i], "78"[i]),
            ]

    def validate(self, report):
        return bench.validate(report, self.pins, self.html, self.contents)

    def test_coalescing_and_batch_hits_preserve_keys(self):
        keys = self.validate(self.report)["keys_sha256"]
        self.report["reports"]["b"][0]["status"] = "InflightCoalesced"
        self.report.update(cache_hit_count=0, coalesced_count=1)
        self.assertEqual(self.validate(self.report)["keys_sha256"], keys)

    def test_invalid_observations_and_false_reuse(self):
        for step, field, value in (
            (0, "delta_id", self.pins["a"]), (0, "step_name", "changed"),
            (0, "compute_key", "9" * 64), (0, "stderr", "error"),
            (1, "recipe_digest", "4" * 12), (1, "input_digest", "5" * 64),
            (1, "compute_key", "7" * 64), (1, "status", "BatchHit"),
            (1, "stdout", self.report["reports"]["a"][1]["stdout"]),
            (1, "exit_code", False), (1, "exit_code", 1),
        ):
            with self.subTest(step=step, field=field, value=value), self.assertRaises(ValueError):
                bad = copy.deepcopy(self.report)
                bad["reports"]["b"][step][field] = value
                self.validate(bad)

    def test_common_and_changed_steps_have_distinct_keys(self):
        for field in ("recipe_digest", "input_digest", "compute_key"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "overlap"):
                bad = copy.deepcopy(self.report)
                for steps in bad["reports"].values():
                    steps[0][field] = bad["reports"]["b"][1][field]
                self.validate(bad)

    def test_missing_label_and_inconsistent_totals(self):
        for key, value in (("executed_count", 2), ("cache_hit_count", True),
                           ("failed_count", 1), ("reports", {"a": self.report["reports"]["a"]})):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate({**self.report, key: value})


class Diagnostic(unittest.TestCase):
    def test_two_choices_against_real_binary(self):
        named = os.environ.get("VEPO_BIN")
        root = Path(__file__).resolve().parent.parent
        choices = [Path(named)] if named else [root / "target" / mode / "vepo" for mode in ("debug", "release")]
        binary = next((path for path in choices if path.is_file()), None)
        if binary is None:
            if named or os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1":
                self.fail("missing vepo binary")
            self.skipTest("set VEPO_BIN or build vepo")

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td).resolve()
            env = dict(PATH=os.environ["PATH"], HOME=td, GIT_CONFIG_NOSYSTEM="1",
                       GIT_CONFIG_GLOBAL=os.devnull)

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=repo, env=env, text=True).strip()

            git("init", "-q", "-b", "main")
            (repo / "scripts").mkdir()
            (repo / bench.PY).write_text(f"values = [x for x in {bench.OLD}]\n")
            (repo / bench.HTML).write_text("/*DATA*/\n")
            git("add", "scripts")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
            revision = git("rev-parse", "HEAD")
            (repo / bench.PY).write_text("unsaved\n")
            result = bench.run_bench(binary.resolve(), repo, 2, 1)
            self.assertEqual((repo / bench.PY).read_text(), "unsaved\n")
            self.assertEqual(git("rev-parse", "HEAD"), revision)
            self.assertFalse((repo / ".vepo").exists())
            self.assertEqual(result["git_storage_only"]["verified"], 2)
            normal, retained = result["normal"], result["retained"]
            self.assertEqual(normal["keys_sha256"], retained["keys_sha256"])
            for arm, refs in ((normal, 3), (retained, 1)):
                self.assertEqual(arm["counts"]["executed_count"], 3)
                self.assertEqual(arm["counts"]["cache_hit_count"], 1)
                self.assertEqual(arm["persistent"], dict(action_count=0, artifact_count=0, artifact_bytes=0))
                self.assertEqual(arm["ledger"], dict(refs=refs, deltas=refs, operations=refs, parents=refs - 1))


if __name__ == "__main__":
    unittest.main()
