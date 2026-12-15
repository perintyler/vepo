"""Run with python3 -m unittest discover -s scripts -p 'test_git_workflow_bench.py'."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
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


class FakeRun(unittest.TestCase):
    """Runs main() with fake scenarios: no vepo binary, no real fixture, nothing timed that
    matters. (scripts/test_bench_tiers.py runs the tiers end to end when a binary exists.)"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.verify = Mock(return_value=None)

    def scenario(self, E):
        cases = []
        for fam, tool in (("git", "git (single checkout)"), ("worktree", "git worktree"), ("vepo", "vepo")):
            if E.wants(fam):
                cases.append(bench.Case("test", tool, dict, lambda _: [bench.Step("work", fn=lambda: time.sleep(0.002))],
                                        self.verify, lambda _: None))
        return cases

    def run_main(self, name: str, *args: str) -> tuple[dict, str, str]:
        out = self.root / name
        argv = ["bench", "--vepo", "vepo", "--repos", "requests", "--scenarios", "start-edit", "--out", str(out),
                "--baselines", str(self.root / "baselines"), *args]
        log = io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            patch.dict(bench.SCENARIOS, {"start-edit": self.scenario}),
            patch.object(bench, "DISK_ROOT", None),
            patch.object(bench, "machine", return_value={"platform": "test"}),
            patch.object(bench, "machine_key", return_value={"system": "test"}),
            patch.object(bench, "tool_versions", return_value={}),
            patch.object(bench, "competitor_versions", return_value={"git": "git version 0"}),
            patch.object(bench, "measure_anchor", return_value=50.0),
            patch.object(bench, "sh", return_value=Mock(stdout="a")),
            patch.object(bench, "ensure_fixture", return_value=self.root),
            contextlib.redirect_stdout(log),
        ):
            self.assertEqual(bench.main(), 0, log.getvalue())
        return json.loads((out / "results.json").read_text()), (out / "results.md").read_text(), log.getvalue()

    def render(self, name: str, *args: str) -> subprocess.CompletedProcess:
        script = Path(__file__).resolve().parent / "render_bench.py"
        return subprocess.run([sys.executable, str(script), str(self.root / name / "results.json"), *args],
                              capture_output=True, text=True)


class TierOutputTest(FakeRun):
    def test_compare_outputs_say_small_differences_mean_nothing_and_mark_stored_rows(self):
        first, _, _ = self.run_main("first", "--tier", "compare")
        self.assertEqual({r.get("source") for r in first["results"]}, {None})  # nothing stored yet: all measured
        data, markdown, terminal = self.run_main("second", "--tier", "compare")

        # The 15% statement is in all three outputs.
        self.assertEqual(data["meta"]["comparison"]["min_meaningful_difference"], 0.15)
        self.assertFalse(data["meta"]["comparison"]["publishable"])
        for text in (data["meta"]["comparison"]["note"], markdown, terminal):
            self.assertIn("Differences under about 15% are not meaningful", text)

        # Stored rows are marked as stored, in the data and in the table.
        by_tool = {r["tool"]: r for r in data["results"]}
        self.assertIsNone(by_tool["vepo"].get("source"))
        for tool in ("git (single checkout)", "git worktree"):
            self.assertEqual(by_tool[tool]["source"], "stored")
            self.assertEqual(by_tool[tool]["stored"]["tier"], "compare")
            self.assertIn(f"| {tool} *(stored)* |", markdown)
        self.assertNotIn("| vepo *(stored)*", markdown)

        # They can't feed a published table, and a draft repeats the statement.
        refused = self.render("second")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("compare-tier run, not proof", refused.stderr)
        draft = self.render("second", "--draft")
        self.assertEqual(draft.returncode, 0, draft.stderr)
        self.assertIn("Differences under about 15% are not meaningful", draft.stdout)
        self.assertIn(", stored)", draft.stdout)

    def test_a_difference_under_15_percent_against_a_stored_row_is_not_a_win(self):
        import render_bench

        def row(tool, ms, **extra):
            return dict(scenario="start+edit", repo="requests", tool=tool, median_ms=ms, **extra)

        stored = {"source": "stored", "stored": {"measured": "2026-12-01T00:00:00", "tier": "proof", "anchor_ms": 1}}
        close = render_bench.summary([row("git (single checkout)", 110.0, **stored), row("vepo", 100.0)], set())
        self.assertIn("not meaningful: under 15% across runs", close)
        self.assertNotIn("faster", close)
        far = render_bench.summary([row("git (single checkout)", 200.0, **stored), row("vepo", 100.0)], set())
        self.assertIn("2.0× faster", far)
        # Measured in the same run, the same 10% is a result.
        same_run = render_bench.summary([row("git (single checkout)", 110.0), row("vepo", 100.0)], set())
        self.assertIn("1.1× faster", same_run)

    def test_explore_proof_and_noisy_results_at_the_renderer(self):
        data, markdown, terminal = self.run_main("explore", "--tier", "explore")
        self.assertEqual({bench.family(r["tool"]) for r in data["results"]}, {"vepo"})
        self.assertNotIn("comparison", data["meta"])
        self.assertNotIn("15%", markdown + terminal)
        refused = self.render("explore")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("explore-tier run, not proof", refused.stderr)

        data, _, _ = self.run_main("proof", "--tier", "proof")
        self.assertEqual(self.render("proof").returncode, 0)
        data["meta"]["load"] = {"noisy": True, "noisy_reasons": ["load 9.00 at start is above 4.0"]}
        (self.root / "proof" / "results.json").write_text(json.dumps(data))
        refused = self.render("proof")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("noisy run", refused.stderr)
        self.assertEqual(self.render("proof", "--draft").returncode, 0)

    def test_every_tier_verifies_every_iteration(self):
        for tier, rounds in (("explore", 1), ("compare", 4), ("proof", 8)):  # warm-up + timed
            self.verify.reset_mock()
            data, _, _ = self.run_main(f"verify-{tier}", "--tier", tier, "--baselines", str(self.root / f"b-{tier}"))
            measured = [r for r in data["results"] if r.get("source") != "stored"]
            self.assertEqual(self.verify.call_count, rounds * len(measured), tier)


class ArchivedResultsTest(unittest.TestCase):
    """Result files already published under docs/benchmarks must keep rendering."""

    def test_archived_results_render(self):
        root = Path(__file__).resolve().parent.parent / "docs" / "benchmarks"
        files = sorted((root / "2026-12-12").glob("*/*.json")) + [root / "2026-12-14-quiet" / "linux.json"]
        self.assertGreaterEqual(len(files), 7)
        script = Path(__file__).resolve().parent / "render_bench.py"
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                full = Path(tmp) / "full.md"
                p = subprocess.run([sys.executable, str(script), str(f), "--full", str(full)], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, f"{f}: {p.stderr}")
                self.assertIn("| Operation | Repo |", p.stdout)
                self.assertIn("| Tool | Median |", full.read_text())


if __name__ == "__main__":
    unittest.main()
