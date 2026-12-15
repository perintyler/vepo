"""Run with python3 -m unittest discover -s scripts -p 'test_git_workflow_bench.py'."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import git_workflow_bench as bench


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        fx = bench.FIXTURES["linux"]
        probe = self.root / fx.edit_a.path
        probe.parent.mkdir(parents=True)
        probe.write_text(fx.edit_a.old)
        self.env = bench.Env(fx, self.root, self.root / "scratch", Path("/usr/bin/true"))
        self.env.copy = Mock(return_value=self.root)
        self.env.clove_init = Mock()
        self.env.v = Mock()
        self.env.git = Mock()

    @patch("shutil.which", return_value="installed")
    def test_focus_skips_expensive_setup_and_retains_controls(self, _which):
        self.env.slot_focus = True
        cases = bench.scenario_open_n(self.env, 4) + bench.scenario_start_edit(self.env)
        self.assertEqual([c.args[0] for c in self.env.copy.call_args_list],
                         ["sparse-open4", "clove-open4", "vepo-open4", "git", "sparse", "clove", "vepo"])
        self.assertIn("git (single checkout)", {case.tool for case in cases})
        self.assertEqual(sum(case.tool == "clove" for case in cases), 2)

    @patch("shutil.which", return_value="installed")
    @patch.object(bench, "sh")
    def test_default_includes_all_competitors_and_clove_uses_fresh_branches(self, _sh, _which):
        opened = bench.scenario_open_n(self.env, 1)
        edited = bench.scenario_start_edit(self.env)
        self.assertTrue({"git worktree", "Worktrunk"} <= {case.tool for case in opened})
        self.assertTrue({"git worktree", "jj"} <= {case.tool for case in edited})
        clove = next(case for case in edited if case.tool == "clove")
        with patch("time.monotonic_ns", side_effect=[100, 101]):
            self.assertNotEqual(clove.setup()["n"], clove.setup()["n"])

    @patch.dict(os.environ, VEPO_BENCH_LAZY_SLOT="1")
    @patch("shutil.which", return_value="installed")
    def test_clove_verification_records_first_use(self, _which):
        self.env.slot_focus = True
        header = self.root / "include/linux/kernel.h"
        header.parent.mkdir(parents=True)
        header.write_text("header")
        self.env.git.return_value.stdout = self.env.fx.edit_a.path
        case = next(c for c in bench.scenario_open_n(self.env, 1) if c.tool == "clove")
        state = {"paths": [self.root]}
        self.assertIsNone(case.verify(state))
        self.assertEqual(set(state["first_use"]), {"probe_ms", "git_ms"})
        self.env.git.return_value.stdout = ""
        self.assertIn("wrong Git index", case.verify(state))

    def test_checkpoints_exclude_warmup_and_failed_samples(self):
        history = []
        verify = Mock(side_effect=[None, None, "wrong output", None])
        case = bench.Case("test", "dummy", dict, lambda _: [], verify, lambda _: None)
        bench.run_cases([case], 3, 1, lambda n: history.append((n, len(case.samples))))
        self.assertEqual(history, [(1, 1), (2, 1), (3, 2)])
        self.assertEqual(len(case.failures), 1)

    def test_focus_rejects_unrelated_scenarios_before_setup(self):
        args = ["bench", "--vepo", "vepo", "--slot-focus", "--scenarios", "open1,switch"]
        with patch.object(sys, "argv", args), contextlib.redirect_stderr(io.StringIO()) as error:
            with self.assertRaises(SystemExit) as caught:
                bench.main()
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("--slot-focus requires", error.getvalue())

    def test_interrupted_round_preserves_previous_checkpoint_and_finished_scenario(self):
        out = self.root / "results"
        args = ["bench", "--vepo", "vepo", "--repos", "linux", "--scenarios", "open1,open4",
                "--slot-focus", "--warmup", "0", "--iterations", "2", "--out", str(out)]
        case = bench.Case("test", "dummy", dict, lambda _: [], lambda _: None, lambda _: None)
        interrupted = bench.Case("test", "second", Mock(side_effect=[{}, KeyboardInterrupt]),
                                 lambda _: [], lambda _: None, lambda _: None)
        scenarios = {"open1": lambda _: [case], "open4": lambda _: [interrupted]}
        with (
            patch.object(sys, "argv", args),
            patch.dict(bench.SCENARIOS, scenarios),
            patch.object(bench, "DISK_ROOT", None),
            patch.object(bench, "machine", return_value={}),
            patch.object(bench, "tool_versions", return_value={}),
            patch.object(bench, "sh", return_value=Mock(stdout="a")),
            patch.object(bench, "ensure_fixture", return_value=self.root),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            with self.assertRaises(KeyboardInterrupt):
                bench.main()
        progress = json.loads((out / "progress.json").read_text())
        self.assertTrue(progress["partial"])
        self.assertTrue(progress["meta"]["slot_focus"])
        self.assertEqual((progress["scenario"], progress["completed"]), ("open4", 1))
        self.assertEqual(progress["rows"][0]["n"], 1)
        results = json.loads((out / "results.json").read_text())
        self.assertEqual([(r["tool"], r["n"]) for r in results["results"]], [("dummy", 2)])


if __name__ == "__main__":
    unittest.main()
