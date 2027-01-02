"""Exercise both Git policies and Vepo on a tiny, local, pinned fixture."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent_workload_bench import clean_env
import vepo_workload_bench as bench
import vepo_workload_cases as cases
import vepo_workload_git as git_control


EDITS = (
    ("first", "value = 0", "value = 1"),
    ("second", "value = 0", "value = 2"),
    ("queue_bench", "value = 0", "value = -1"),
    ("queue_report", "value = 0", "value = -2"),
)
CHECK = ["sh", "-c", "if grep -q '^value = -' scripts/*.py; then exit 23; else test $? -eq 1; fi"]


# Reach isolation with the expected aggregate exit. Each bad edit alone
# produces a worker error, which should invalidate the entire trial.
WORKER_ERROR = ["sh", "-c", """
    count=$(grep -l '^value = -' scripts/*.py | wc -l)
    if [ "$count" -eq 2 ]; then exit 23; fi
    if [ "$count" -eq 1 ]; then exit 127; fi
    exit 0
"""]


class WorkloadTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        scripts = self.repo / "scripts"
        scripts.mkdir(parents=True)
        self.env = clean_env(Path(tmp.name))
        self.git("init", "-qb", "main")
        for name, old, _ in EDITS:
            (scripts / f"{name}.py").write_text(old + "\n")
        self.git("add", "scripts")
        self.git("commit", "-qm", "fixture")
        self.base = self.git("rev-parse", "HEAD")
        # Build the reference tree independently of either benchmark backend.
        for name, _, new in EDITS[:2]:
            (scripts / f"{name}.py").write_text(new + "\n")
        self.git("add", "scripts")
        self.tree = self.git("write-tree")
        self.git("restore", "--source=HEAD", "--staged", "--worktree", "scripts")
        fixture = patch.multiple(cases, BASE=self.base, CHECK=CHECK, _EDITS=EDITS)
        fixture.start()
        self.addCleanup(fixture.stop)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def binary(self):
        named = os.environ.get("VEPO_BIN")
        root = Path(__file__).resolve().parent.parent
        choices = [Path(named)] if named else [root / "target" / mode / "vepo" for mode in ("debug", "release")]
        binary = next((path for path in choices if path.is_file()), None)
        if binary is None:
            if named or os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1":
                self.fail("missing vepo binary")
            self.skipTest("set VEPO_BIN or build vepo")
        return binary.resolve()

    def test_exact_tree_and_negative_controls_across_both_orders(self):
        binary = self.binary()
        for all_pass in (False, True):
            with self.subTest(all_pass=all_pass):
                report = bench.run(self.repo, binary, slots=2, all_pass=all_pass)
                self.assertEqual(report["tree"], self.tree)
                runs = report["runs"]
                self.assertEqual([r["arm"] for r in runs],
                                 ["vepo", "single", "pooled", "pooled", "single", "vepo"])
                for run in runs:
                    self.assertEqual(run["tree"], self.tree)
                    self.assertEqual(run["accepted"], ["cand-00", "cand-01"])
                    self.assertEqual(run["rejected"], [] if all_pass else ["cand-02", "cand-03"])
                    self.assertFalse(run["publication_verified"])
                    if run["arm"] != "vepo":
                        self.assertEqual(run["solo_checks"], 0 if all_pass else 4)
                        self.assertEqual(run["trial_exit"], 0 if all_pass else 23)
                self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
                self.assertEqual(self.git("status", "--porcelain"), "")

    def test_unexpected_solo_exit_aborts_both_git_controls(self):
        tasks = cases.tasks(self.repo, self.env)
        for single in (False, True):
            with self.subTest(single=single), self.assertRaisesRegex(RuntimeError, "127"):
                git_control.bench(self.repo, tasks, 2, WORKER_ERROR, 23, single=single,
                                  score=self.fail, clean_env=clean_env)

    def test_unexpected_solo_exit_aborts_vepo(self):
        with patch.object(cases, "CHECK", WORKER_ERROR), self.assertRaisesRegex(
            RuntimeError, "unexpected queue outcomes"
        ):
            bench.run(self.repo, self.binary(), slots=2)

    def test_rejects_dirty_fixture(self):
        (self.repo / "scripts" / "first.py").write_text("value = 42\n")
        with self.assertRaises(ValueError):
            cases.tasks(self.repo, self.env)


if __name__ == "__main__":
    unittest.main()
