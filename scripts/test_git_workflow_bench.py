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

CLEAN_BINARY = {"path": "vepo", "sha256": "0" * 64, "size_bytes": 1, "version": "vepo 0.1.0 (abc1234, clean)",
                "revision": "abc1234", "dirty": False}


class EverydayOutputTest(unittest.TestCase):
    edits = [("a.py", b"first\n", b"first\n# edit\n")]
    hunk = "--- a/a.py\n+++ b/a.py\n@@ -1 +1,2 @@\n first\n+# edit\n"
    git = "diff --git a/a.py b/a.py\nindex abc..def 100644\n"
    vepo = "Delta 123456789012 (1 ops, 0 conflicts):\n  [T2] a.py :: hunk:1..1\n\n"

    def test_garbage_or_deletion_is_not_the_requested_status(self):
        self.assertIsNotNone(bench._git_status_check("", set()))
        self.assertIsNotNone(bench._jj_status_check("garbage", set(), set()))
        self.assertIsNotNone(bench._git_status_check("\tdeleted: a.py", {"a.py"}))
        self.assertIsNotNone(bench._jj_status_check("D a.py", {"a.py"}, set()))

    def test_status_requires_same_revision_and_per_path_operation_census(self):
        status = "  work  123456789012  (3 ops)\n"
        stat = ("Delta 123456789012 (3 ops, 0 conflicts):\n"
                "  a.py     | 1 op(s)\n  b.py     | 2 op(s)\n 2 file(s) changed, 3 op(s)\n")
        paths = {"a.py", "b.py"}
        self.assertIsNone(bench._vepo_status_check(status, stat, paths))
        for bad in (status.replace("3 ops", "1 ops"), status.replace("1234", "abcd"),
                    status + status, status.replace("ops", "ops, 1 CONFLICTS")):
            with self.subTest(bad=bad):
                self.assertIsNotNone(bench._vepo_status_check(bad, stat, paths))
        for bad in (stat.replace("b.py", "c.py"), stat.replace("2 op(s)", "3 op(s)"),
                    stat.replace("0 conflicts", "1 conflicts")):
            with self.subTest(bad=bad):
                self.assertIsNotNone(bench._vepo_status_check(status, bad, paths))

    def test_diff_requires_exact_patch_for_every_path(self):
        for vepo, prefix in [(False, self.git), (True, self.vepo)]:
            valid = prefix + self.hunk
            self.assertIsNone(bench._check_append_diff(valid, {"a.py"}, self.edits, vepo=vepo))
            for bad in (prefix, valid + valid, valid.replace("first", "wrong context"),
                        valid.replace("edit", "wrong edit"), valid.replace("b/a.py", "b/b.py"),
                        valid.replace("+1,2", "+2,2"), valid + "+extra\n"):
                with self.subTest(vepo=vepo, bad=bad):
                    self.assertIsNotNone(bench._check_append_diff(bad, {"a.py"}, self.edits, vepo=vepo))

    def test_clean_diff_must_be_empty_apart_from_vepo_header(self):
        clean = "Delta 123456789012 (0 ops, 0 conflicts):\n"
        self.assertIsNone(bench._check_append_diff("", set(), self.edits))
        self.assertIsNone(bench._check_append_diff(clean, set(), self.edits, vepo=True))
        self.assertIsNotNone(bench._check_append_diff("garbage", set(), self.edits))
        self.assertIsNotNone(bench._check_append_diff(clean + "unexpected", set(), self.edits, vepo=True))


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
        # Each round runs the case and its noise-control twin: interrupt the second round.
        interrupted = bench.Case("test", "second", Mock(side_effect=[{}, {}, KeyboardInterrupt]),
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
        self.assertEqual([(r["tool"], r["n"]) for r in results["results"]],
                         [("dummy", 2), ("dummy [noise control]", 2)])


class FakeRun(unittest.TestCase):
    """Runs main() with fake scenarios: no vepo binary, no real fixture, nothing timed that
    matters. (scripts/test_bench_tiers.py runs the tiers end to end when a binary exists.)"""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.verify = Mock(return_value=None)
        self.fail_tool = None  # a tool whose result is always wrong
        self.anchor_calls = 0

    def verifier(self, tool: str):
        return (lambda _: "wrong") if tool == self.fail_tool else self.verify

    def scenario(self, E):
        cases = []
        for fam, tool in (("git", "git (single checkout)"), ("worktree", "git worktree"), ("vepo", "vepo")):
            if E.wants(fam):
                cases.append(bench.Case("test", tool, dict, lambda _: [bench.Step("work", fn=lambda: time.sleep(0.002))],
                                        self.verifier(tool), lambda _: None))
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
            patch.object(bench, "measure_anchor", return_value=50.0) as anchor,
            patch.object(bench, "binary_identity", return_value=dict(CLEAN_BINARY)),
            patch.object(bench, "sh", return_value=Mock(stdout="a")),
            patch.object(bench, "ensure_fixture", return_value=self.root),
            contextlib.redirect_stdout(log),
        ):
            self.assertEqual(bench.main(), 0, log.getvalue())
        self.anchor_calls = anchor.call_count
        return json.loads((out / "results.json").read_text()), (out / "results.md").read_text(), log.getvalue()

    def render(self, name: str, *args: str) -> subprocess.CompletedProcess:
        script = Path(__file__).resolve().parent / "render_bench.py"
        return subprocess.run([sys.executable, str(script), str(self.root / name / "results.json"), *args],
                              capture_output=True, text=True)


class TierOutputTest(FakeRun):
    def test_compare_outputs_say_small_differences_mean_nothing_and_mark_stored_rows(self):
        first, _, _ = self.run_main("first", "--tier", "proof", "--save-baselines")
        self.assertEqual({r.get("source") for r in first["results"]}, {None})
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
            self.assertEqual(by_tool[tool]["stored"]["tier"], "proof")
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

    def test_without_tier_the_run_is_explore_says_so_and_cannot_be_published(self):
        data, markdown, terminal = self.run_main("default")
        self.assertEqual(bench.DEFAULT_TIER, "explore")
        self.assertEqual(data["meta"]["tier"], "explore")
        self.assertEqual((data["meta"]["iterations"], data["meta"]["warmup"]), (1, 0))
        self.assertEqual({bench.family(r["tool"]) for r in data["results"]}, {"vepo"})
        self.assertIn("tier explore (the default; pass --tier proof", terminal)
        self.assertIn("(explore tier, not for publication)", terminal)
        self.assertIn("Explore-tier run: not for docs", markdown)
        # Publication rests on the renderer, not on the default.
        refused = self.render("default")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("explore-tier run, not proof", refused.stderr)

        # Asking for a tier, even the default one, drops the "(the default" note.
        _, _, terminal = self.run_main("explicit", "--tier", "explore")
        self.assertIn("tier explore: 1 iterations", terminal)
        _, _, terminal = self.run_main("explicit-proof", "--tier", "proof")
        self.assertIn("tier proof: 7 iterations", terminal)
        self.assertIn("(proof tier)", terminal)

    def test_default_tier_accepts_tools_and_refuses_save_baselines(self):
        data, _, _ = self.run_main("default-tools", "--tools", "vepo,git")
        self.assertEqual(data["meta"]["tier"], "explore")
        self.assertEqual({bench.family(r["tool"]) for r in data["results"]}, {"vepo", "git"})
        argv = ["bench", "--vepo", "vepo", "--save-baselines"]
        with patch.object(sys, "argv", argv), contextlib.redirect_stderr(io.StringIO()) as err, \
                self.assertRaises(SystemExit) as exit_:
            bench.main()
        self.assertEqual(exit_.exception.code, 2)
        self.assertIn("--tier proof or compare", err.getvalue())

    def test_every_tier_verifies_every_iteration(self):
        for tier, rounds in (("explore", 1), ("compare", 4), ("proof", 8)):  # warm-up + timed
            self.verify.reset_mock()
            data, _, _ = self.run_main(f"verify-{tier}", "--tier", tier, "--baselines", str(self.root / f"b-{tier}"))
            measured = [r for r in data["results"] if r.get("source") != "stored"]
            self.assertEqual(self.verify.call_count, rounds * len(measured), tier)


def fake_case(tool: str, scenario: str = "test", **kw) -> "bench.Case":
    return bench.Case(scenario, tool, dict, lambda _: [], lambda _: None, lambda _: None, **kw)


class OrderTest(unittest.TestCase):
    def test_first_round_is_the_declared_order_and_every_round_is_a_permutation(self):
        for n in range(1, 12):
            self.assertEqual(bench.round_order(n, 0), list(range(n)))
            for r in range(3 * n):
                self.assertEqual(sorted(bench.round_order(n, r)), list(range(n)), (n, r))

    def test_rotation_moves_every_tool_through_every_position(self):
        for n in (2, 3, 4, 7, 10):
            rounds = [bench.round_order(n, r) for r in range(n, 2 * n)]  # any n consecutive rounds
            for position in range(n):
                self.assertEqual(sorted(order[position] for order in rounds), list(range(n)), (n, position))

    def test_rotation_changes_which_tool_ran_just_before(self):
        n = 6
        before: dict[int, set] = {k: set() for k in range(n)}
        for r in range(1, n):
            order = bench.round_order(n, r)
            for prev, cur in zip(order, order[1:]):
                before[cur].add(prev)
        # Fixed order gives every tool one predecessor for the whole run. Here each tool
        # follows at least four different ones in five rounds.
        self.assertTrue(all(len(v) >= 4 for v in before.values()), before)

    def test_run_cases_runs_in_the_rotated_order_and_records_it(self):
        ran = []
        cases = [bench.Case("test", name, lambda name=name: ran.append(name) or {}, lambda _: [],
                            lambda _: None, lambda _: None) for name in "abcd"]
        orders = bench.run_cases(cases, iterations=3, warmup=1)
        self.assertEqual([o["warmup"] for o in orders], [True, False, False, False])
        self.assertEqual(orders[0]["order"], list("abcd"))
        self.assertEqual([name for o in orders for name in o["order"]], ran)  # what was recorded is what ran
        self.assertEqual(len({tuple(o["order"]) for o in orders}), 4)  # no two rounds alike
        self.assertEqual({o["order"][0] for o in orders}, set("abcd"))  # each tool went first once

    def test_a_dropped_case_is_not_in_the_recorded_order(self):
        bad = bench.Case("test", "bad", dict, lambda _: [], lambda _: "wrong", lambda _: None)
        orders = bench.run_cases([fake_case("good"), bad], iterations=4, warmup=0)
        self.assertEqual([("bad" in o["order"]) for o in orders], [True, True, False, False])


class WorstCaseTest(unittest.TestCase):
    def summarized(self, samples):
        case = fake_case("t")
        case.samples = list(samples)
        return bench.summarize(case)

    def test_under_twenty_samples_p95_is_the_maximum_and_says_so(self):
        row = self.summarized([4, 4, 4, 4, 4, 4, 38])
        self.assertEqual((row["median_ms"], row["max_ms"], row["p95_ms"], row["p95_is_max"]), (4, 38, 38, True))
        self.assertTrue(self.summarized([1] * 18 + [50])["p95_is_max"])

    def test_from_twenty_samples_p95_is_a_sample_not_an_interpolation(self):
        row = self.summarized(range(1, 41))  # 1..40: nearest rank 95% is the 38th
        self.assertEqual((row["p95_ms"], row["max_ms"], row["p95_is_max"]), (38, 40, False))
        row = self.summarized([1.0] * 19 + [100.0])  # 20 samples: the 19th
        self.assertEqual((row["p95_ms"], row["max_ms"]), (1.0, 100.0))

    def test_results_md_prints_it(self):
        row = dict(self.summarized([4, 4, 38]), repo="r")
        text = bench.render_markdown([row])
        self.assertIn("| 38.0 (= max) | 38.0 ms |", text)
        self.assertIn("p95 is the maximum where n < 20", text)


class NoiseFloorTest(unittest.TestCase):
    def test_the_plain_git_baseline_is_the_one_that_runs_twice(self):
        cases = [fake_case("jj"), fake_case("git worktree"), fake_case("git (single checkout)"), fake_case("vepo")]
        out = bench.add_noise_controls(cases)
        self.assertEqual([c.tool for c in out][:4], [c.tool for c in cases])
        twin = out[4]
        self.assertEqual((twin.tool, twin.control_of), ("git (single checkout) [noise control]", "git (single checkout)"))
        self.assertEqual(bench.family(twin.tool), "git")
        # Same callbacks, separate samples.
        self.assertIs(twin.steps, cases[2].steps)
        twin.samples.append(1.0)
        twin.metrics.setdefault("cpu_ms", []).append(1.0)
        self.assertEqual((cases[2].samples, cases[2].metrics), ([], {}))

    def test_fallbacks_and_one_control_per_scenario_label(self):
        pick = lambda *tools: bench.pick_control([fake_case(t) for t in tools]).tool  # noqa: E731
        self.assertEqual(pick("vepo", "Worktrunk", "git worktree"), "git worktree")
        self.assertEqual(pick("vepo grep (cold index)", "ripgrep", "git grep"), "git grep")
        self.assertEqual(pick("vepo", "jj"), "jj")
        self.assertEqual(pick("vepo slot (cold pool)", "vepo slot (warm pool)"), "vepo slot (cold pool)")  # explore tier
        out = bench.add_noise_controls([fake_case("ripgrep", "search literal"), fake_case("ripgrep", "search regex")])
        self.assertEqual([(c.scenario, c.control_of) for c in out[2:]], [("search literal", "ripgrep"), ("search regex", "ripgrep")])
        self.assertEqual(bench.family("ripgrep [noise control]"), "ripgrep")

    def rows(self, a, b):
        return [
            {"scenario": "s", "tool": "git (single checkout)", "median_ms": a, "n": 7},
            {"scenario": "s", "tool": "vepo", "median_ms": 50.0, "n": 7},
            {"scenario": "s", "tool": "git (single checkout) [noise control]", "median_ms": b, "n": 7,
             "noise_control_of": "git (single checkout)"},
            {"scenario": "other", "tool": "vepo", "median_ms": 1.0, "n": 7},
        ]

    def test_floor_is_the_spread_between_the_twins(self):
        rows = self.rows(100.0, 104.0)
        floors = bench.apply_noise_floor(rows)
        self.assertEqual(floors["s"], {"control": "git (single checkout)", "median_ms": [100.0, 104.0], "n": [7, 7], "spread_pct": 4.0})
        self.assertEqual([r.get("noise_floor_pct") for r in rows], [4.0, 4.0, 4.0, None])
        self.assertEqual(bench.apply_noise_floor(self.rows(104.0, 100.0))["s"]["spread_pct"], 4.0)

    def test_an_unmeasured_floor_is_absent_not_zero(self):
        rows = self.rows(100.0, None)
        floors = bench.apply_noise_floor(rows)
        self.assertIsNone(floors["s"]["spread_pct"])
        self.assertIn("no samples", floors["s"]["why"])
        self.assertTrue(all("noise_floor_pct" not in r for r in rows))
        self.assertIn("Noise floor: not measured", bench.render_markdown([dict(r, repo="r", failures=[], p25_ms=1, p75_ms=1) for r in rows]))

    def test_results_md_prints_the_floor_beside_each_comparison(self):
        rows = self.rows(100.0, 104.0)
        rows[1]["median_ms"] = 97.0  # 3% faster than git: inside the 4% floor
        rows.insert(2, {"scenario": "s", "tool": "jj", "median_ms": 150.0, "n": 7})
        bench.apply_noise_floor(rows)
        text = bench.render_markdown([dict(r, repo="r", failures=[], p25_ms=1, p75_ms=1) for r in rows])
        self.assertIn("Noise floor: 4.0% (`git (single checkout)` run twice in the same loop)", text)
        self.assertIn("| git (single checkout) | 100.0 ms (tie with best: within the 4.0% noise floor) |", text)
        self.assertIn("| jj | 150.0 ms (1.5× best; noise floor 4.0%) |", text)
        self.assertIn("| git (single checkout) [noise control] | 104.0 ms |", text)  # no verdict on the control itself

    def test_render_bench_uses_the_floor_in_place_of_five_percent(self):
        import render_bench

        def table(vepo_ms, floor):
            rows = self.rows(100.0, 100.0 + floor)
            rows[1]["median_ms"] = vepo_ms
            bench.apply_noise_floor(rows)
            return render_bench.summary([dict(r, repo="requests") for r in rows if r["scenario"] == "s"], set())

        # 6% apart: a win under the old fixed band, a tie when the same tool differs from itself by 8%.
        self.assertIn("1.06× (tie: within the 8.0% noise floor)", table(94.3, 8.0))
        self.assertIn("| 8.0% |", table(94.3, 8.0))
        # Twins can agree to 1% by chance: 3% apart stays a tie, under the 5% minimum band.
        self.assertIn("1.03× (tie: under the 5% minimum band) | not recorded | exploratory | 1.0% |", table(97.0, 1.0))
        self.assertIn("0.97× (tie: under the 5% minimum band) | not recorded | exploratory | 1.0% |", table(103.0, 1.0))
        self.assertIn("1.02× (tie: under the 5% minimum band) | not recorded | exploratory | 0.3% |", table(98.0, 0.3))
        # Above both the floor and the minimum band it is a result, either way.
        self.assertIn("**1.09× faster** | not recorded | exploratory | 1.0% |", table(92.0, 1.0))
        self.assertIn("1.08× slower | not recorded | exploratory | 1.0% |", table(108.0, 1.0))
        self.assertIn("**2.0× faster** | not recorded | exploratory | 1.0% |", table(50.0, 1.0))
        # The control is never the "fastest alternative", even when it is the faster twin.
        self.assertNotIn("noise control", table(50.0, -5.0))
        self.assertIn("Noise floor (same tool twice)", table(50.0, 1.0))

    def test_render_bench_keeps_five_percent_for_results_without_a_floor(self):
        import render_bench

        def table(vepo_ms):
            return render_bench.summary([dict(scenario="s", repo="r", tool="git (single checkout)", median_ms=100.0),
                                         dict(scenario="s", repo="r", tool="vepo", median_ms=vepo_ms)], set())

        self.assertIn("1.03× (tie) |", table(97.0))
        self.assertIn("**1.1× faster** |", table(94.0))
        self.assertNotIn("Noise floor", table(94.0))

    def test_a_noise_control_without_a_floor_establishes_nothing(self):
        import render_bench
        rows = [dict(r, repo="r") for r in self.rows(100.0, None) if r["scenario"] == "s"]
        text = render_bench.summary(rows, set())
        self.assertIn("noise floor not measured: no difference established", text)
        self.assertIn("| not measured |", text)

    def test_stored_rows_do_not_bring_another_runs_floor(self):
        entry = {"measured": "2026-12-01T00:00:00", "tier": "proof", "anchor_ms": 1.0,
                 "rows": [{"tool": "git worktree", "median_ms": 5.0, "noise_floor_pct": 2.0}]}
        row = bench.stored_rows(entry, {"vepo"})[0]
        self.assertNotIn("noise_floor_pct", row)
        self.assertEqual(row["stored"]["noise_floor_pct"], 2.0)
        with tempfile.TemporaryDirectory() as tmp:
            store = bench.BaselineStore(Path(tmp), {"system": "test"})
            key = store.key("r", "abc", "s", {})
            store.save(key, 1.0, [dict(r, repo="r") for r in self.rows(100.0, 104.0)], "proof")
            self.assertEqual([r["tool"] for r in store.lookup(key, 1.0)[0]["rows"]], ["git (single checkout)"])


class Tree(dict):
    """What proc_sampler.Sampler.finish() returns."""

    def __init__(self, **kw):
        super().__init__({"peak_rss_kb": 2048, "detached_cpu_s": 0.5, "quiet_s": 0.2, "idle_rss_kb": 1024, "samples": 3, **kw})


class FakeSampler:
    def __init__(self, tree):
        self.tree = tree
        self.stopped = False

    def finish(self, timeout):
        return self.tree

    def stop(self):
        self.stopped = True


class MetricsTest(unittest.TestCase):
    def run_one(self, tree, steps=None, iterations=3):
        child = [sys.executable, "-c", "sum(range(200000))"]
        case = bench.Case("test", "tool", dict, steps or (lambda _: [bench.Step("work", child)]),
                          lambda _: None, lambda _: None)
        sampler = None if tree is None else FakeSampler(tree)
        with patch.object(bench, "start_sampler", return_value=sampler):
            bench.run_cases([case], iterations, 1)
        return bench.summarize(case), case

    def test_a_row_has_cpu_quiet_and_memory(self):
        row, case = self.run_one(Tree())
        self.assertGreater(row["cpu_waited_ms"], 1.0)  # the real child, from wait4
        self.assertEqual(row["cpu_detached_ms"], 500.0)
        self.assertAlmostEqual(row["cpu_ms"], row["cpu_waited_ms"] + 500.0, places=1)
        self.assertEqual((row["quiet_ms"], row["idle_rss_mb"]), (200.0, 1.0))
        self.assertGreater(row["peak_rss_mb"], 2.0)  # the child was bigger than the 2 MB the samples saw
        self.assertEqual({len(v) for v in case.metrics.values()}, {3})  # warm-up round not kept
        self.assertNotIn("quiet_timeouts", row)

    def test_nothing_left_running_is_a_measured_zero(self):
        row, _ = self.run_one(Tree(detached_cpu_s=0.0, quiet_s=0.0, idle_rss_kb=0))
        self.assertEqual((row["quiet_ms"], row["idle_rss_mb"], row["cpu_detached_ms"]), (0.0, 0.0, 0.0))

    def test_without_a_sampler_the_sampled_fields_are_absent(self):
        row, _ = self.run_one(None)
        self.assertIn("cpu_waited_ms", row)
        for name in ("cpu_ms", "cpu_detached_ms", "quiet_ms", "peak_rss_mb", "idle_rss_mb"):
            self.assertNotIn(name, row)
        text = bench.render_markdown([dict(row, repo="r")])
        self.assertIn("| 3 | — | — | — | — | ok |", text)

    def test_a_tree_that_never_went_quiet_has_no_quiet_time(self):
        row, _ = self.run_one(Tree(quiet_s=None, idle_rss_kb=None))
        self.assertNotIn("quiet_ms", row)
        self.assertNotIn("idle_rss_mb", row)
        self.assertEqual(row["quiet_timeouts"], 3)
        self.assertIn("cpu_ms", row)
        self.assertIn("still busy after", bench.render_markdown([dict(row, repo="r")]))

    def test_usage_the_interpreter_did_not_report_leaves_cpu_absent(self):
        with patch.object(bench.proc_sampler, "run", return_value=(Mock(returncode=0), None)):
            row, _ = self.run_one(Tree())
        for name in ("cpu_waited_ms", "cpu_ms", "peak_rss_mb"):
            self.assertNotIn(name, row)
        self.assertEqual(row["cpu_detached_ms"], 500.0)

    def test_children_of_function_steps_are_counted_and_untimed_ones_are_not(self):
        child = [sys.executable, "-c", "sum(range(200000))"]
        verify = Mock(side_effect=lambda _: bench.sh(child, Path.cwd()) and None)
        case = bench.Case("test", "tool", dict, lambda _: [bench.Step("fn", fn=lambda: bench.sh(child, Path.cwd()))],
                          verify, lambda _: None)
        idle = bench.Case("test", "idle", dict, lambda _: [bench.Step("fn", fn=lambda: None)], verify, lambda _: None)
        with patch.object(bench, "start_sampler", return_value=None):
            bench.run_cases([case, idle], 2, 0)
        self.assertGreater(bench.summarize(case)["cpu_waited_ms"], 1.0)
        self.assertEqual(bench.summarize(idle)["cpu_waited_ms"], 0.0)  # verification's children are not the tool's
        self.assertIsNone(bench._USAGE)

    def test_a_failing_step_stops_the_sampler(self):
        sampler = FakeSampler(Tree())
        case = bench.Case("test", "tool", dict, lambda _: [bench.Step("boom", ["false"])], lambda _: None, lambda _: None)
        with patch.object(bench, "start_sampler", return_value=sampler):
            bench.run_cases([case], 1, 0)
        self.assertTrue(sampler.stopped)
        self.assertEqual(len(case.failures), 1)
        self.assertEqual(case.metrics, {})

    def test_which_processes_count_as_left_running(self):
        scope = bench.ProcScope("/w/requests", "/bin/target/vepo", frozenset({10}))
        proc = lambda cmd: bench.proc_sampler.Proc(1, 1, 0.0, cmd)  # noqa: E731
        vepo = bench.daemon_match("vepo slot (already open)", scope)
        self.assertTrue(vepo(11, proc("/bin/target/vepo -C /w/requests/vepo/requests lease start s1 --foreground")))
        self.assertTrue(vepo(11, proc("/bin/target/vepo -C /w/requests/search/requests __build-index abc")))
        self.assertFalse(vepo(11, proc("/bin/target/vepo -C /home/someone/project lease start s1 --foreground")),
                         "the same binary at work in another repository")
        self.assertFalse(vepo(10, proc("/bin/target/vepo -C /w/requests/vepo/requests lease start old --foreground")),
                         "running before the scenario")
        self.assertFalse(vepo(11, proc("/elsewhere/vepo -C /w/requests/vepo/requests lease start s1")), "another build")
        self.assertFalse(vepo(11, proc("git fsmonitor--daemon run")))
        git = bench.daemon_match("git (single checkout)", scope)
        self.assertTrue(git(11, proc("git fsmonitor--daemon run --detach")))
        self.assertTrue(git(11, proc("watchman --foreground")))
        self.assertTrue(git(11, proc("some-helper --root /w/requests/git")))
        self.assertFalse(git(11, proc("/bin/target/vepo -C /w/requests/vepo/requests lease start s1 --foreground")),
                         "a vepo daemon is not Git's")
        self.assertFalse(git(11, proc("unrelated")))
        self.assertFalse(git(10, proc("watchman --foreground")), "running before the scenario")

    def test_a_symlink_to_the_binary_under_test_is_the_binary_under_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp).resolve() / "target" / "vepo"
            real.parent.mkdir()
            real.write_text("")
            link = Path(tmp).resolve() / "bin" / "vepo"
            link.parent.mkdir()
            link.symlink_to(real)
            match = bench.daemon_match("vepo", bench.ProcScope("/w", str(real), frozenset()))
            self.assertTrue(match(11, bench.proc_sampler.Proc(1, 1, 0.0, f"{link} -C /w/requests lease start s --foreground")))

    def test_cold_cases_say_so(self):
        self.assertEqual(bench.summarize(fake_case("t", cache="cold tool cache")).get("cache_state"), None)  # no samples
        case = fake_case("t", cache="cold tool cache")
        case.samples = [1.0]
        self.assertEqual(bench.summarize(case)["cache_state"], "cold tool cache")
        case = fake_case("t")
        case.samples = [1.0]
        self.assertEqual(bench.summarize(case)["cache_state"], "warm")


class RunConditionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def binary(self, version_line: str) -> Path:
        path = self.root / "vepo"
        path.write_text(f"#!/bin/sh\necho '{version_line}'\n")
        path.chmod(0o755)
        return path

    def test_binary_hash_and_the_revision_it_reports(self):
        import hashlib
        path = self.binary("vepo 0.1.0 (9d5071b, dirty)")
        info = bench.binary_identity(path)
        self.assertEqual(info["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual((info["version"], info["revision"], info["dirty"]), ("vepo 0.1.0 (9d5071b, dirty)", "9d5071b", True))
        self.assertEqual(info["size_bytes"], path.stat().st_size)
        self.assertEqual(bench.binary_identity(self.binary("vepo 0.1.0 (abc1234, clean)"))["dirty"], False)

    def test_a_symlinked_binary_is_hashed_through_the_link(self):
        import hashlib
        path = self.binary("vepo 0.1.0 (9d5071b, clean)")
        link = self.root / "link"
        link.symlink_to(path)
        self.assertEqual(bench.binary_identity(link)["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_an_unknown_revision_is_null_and_never_the_harness_checkout(self):
        info = bench.binary_identity(self.binary("vepo 0.1.0 (unknown)"))
        self.assertIsNotNone(info["sha256"])
        self.assertEqual((info["revision"], info["dirty"]), (None, None))
        missing = bench.binary_identity(self.root / "nope")
        self.assertEqual({missing[k] for k in ("sha256", "size_bytes", "version", "revision", "dirty")}, {None})

    def test_filesystem_types(self):
        kind = bench.fs_type(self.root)
        self.assertTrue(kind and kind.strip(), "this platform's stat should name the filesystem")
        self.assertEqual(bench.fs_type(self.root / "not" / "there" / "yet"), kind)
        fs = bench.filesystems(self.root / "work", self.root / "fixtures")
        self.assertEqual((fs["work"]["type"], fs["fixtures"]["type"]), (kind, kind))
        self.assertEqual(set(fs), {"work", "fixtures", "tmp", "vepo_home_cache", "mixed"})
        self.assertIn(fs["mixed"], (True, False))
        with patch.object(bench, "fs_type", side_effect=lambda p: "ext4" if "work" in str(p) else "btrfs"):
            self.assertTrue(bench.filesystems(self.root / "work", self.root / "fixtures")["mixed"])
        with patch.object(bench, "fs_type", return_value=None):
            fs = bench.filesystems(self.root / "work", self.root / "fixtures")
            self.assertEqual((fs["work"]["type"], fs["mixed"]), (None, None))

    def test_filesystem_type_from_bsd_mount_output(self):
        out = ("/dev/disk3s1s1 on / (apfs, sealed, local, read-only, journaled)\n"
               "devfs on /dev (devfs, local, nobrowse)\n"
               "/dev/disk3s5 on /System/Volumes/Data (apfs, local, journaled, nobrowse, protect)\n"
               "/dev/disk9s1 on /Volumes/Scratch Disk (hfs, local, nodev, nosuid, journaled)\n"
               "map auto_home on /System/Volumes/Data/home (autofs, automounted, nobrowse)\n")
        self.assertEqual(bench.mount_fs_type(out, Path("/System/Volumes/Data/work/x")), "apfs")
        self.assertEqual(bench.mount_fs_type(out, Path("/Volumes/Scratch Disk/work")), "hfs")
        self.assertEqual(bench.mount_fs_type(out, Path("/System/Volumes/Data/home/u")), "autofs")
        self.assertEqual(bench.mount_fs_type(out, Path("/usr/local")), "apfs")
        self.assertIsNone(bench.mount_fs_type("", Path("/usr/local")))
        self.assertNotEqual(bench.fs_type(self.root), "/")  # what `stat -f %T` says on macOS

    def test_paths_do_not_carry_the_home_directory(self):
        self.assertEqual(bench._tilde(Path.home() / ".cache" / "vepo"), "~/.cache/vepo")
        self.assertEqual(bench._tilde(Path("/srv/bench")), "/srv/bench")


class ResultFileTest(FakeRun):
    """The result file of a whole (fake) run, in each tier."""

    def scenario(self, E):
        child = [sys.executable, "-c", "sum(range(100000))"]
        cases = []
        for fam, tool in (("git", "git (single checkout)"), ("worktree", "git worktree"), ("vepo", "vepo")):
            if E.wants(fam):
                cases.append(bench.Case("start+edit", tool, dict, lambda _: [bench.Step("work", child)],
                                        self.verify, lambda _: None))
        return cases

    def check(self, data: dict, tier: str, rounds: int, measured: list[str]):
        meta = data["meta"]
        self.assertNotIn("sampler_error", meta)
        # Run conditions.
        orders = meta["tool_order"]["requests/start-edit"]
        self.assertEqual(len(orders), rounds)
        self.assertEqual([o["warmup"] for o in orders], [tier != "explore"] + [False] * (rounds - 1))
        self.assertEqual(orders[0]["order"], measured)
        self.assertTrue(all(sorted(o["order"]) == sorted(measured) for o in orders))
        self.assertEqual(set(meta["binary"]), {"path", "sha256", "size_bytes", "version", "revision", "dirty"})
        self.assertIsNotNone(meta["filesystems"]["work"]["type"])
        self.assertIn("page_cache", meta["run_conditions"])
        self.assertIn("cpu_ms", meta["metrics"])
        floor = meta["noise_floor"]["requests/start+edit"]
        self.assertEqual(floor["control"], measured[0])
        self.assertIsNotNone(floor["spread_pct"])
        # Every measured row.
        rows = [r for r in data["results"] if r.get("source") != "stored"]
        self.assertEqual([r["tool"] for r in rows], measured)
        for r in rows:
            for name in ("max_ms", "p95_ms", "cpu_ms", "cpu_waited_ms", "cpu_detached_ms", "quiet_ms",
                         "peak_rss_mb", "idle_rss_mb", "noise_floor_pct", "cache_state"):
                self.assertIn(name, r, f"{tier}: {r['tool']}")
            self.assertTrue(r["p95_is_max"])
            self.assertGreater(r["cpu_ms"], 0)
            self.assertGreater(r["peak_rss_mb"], 1)
            self.assertEqual((r["quiet_ms"], r["idle_rss_mb"]), (0.0, 0.0))  # these fakes leave nothing running
            self.assertEqual(r["cache_state"], "no warm-up" if tier == "explore" else "warm")
            self.assertEqual(r["noise_floor_pct"], floor["spread_pct"])
        self.assertEqual(rows[-1]["noise_control_of"], measured[0])

    def test_metrics_and_run_conditions_in_every_tier(self):
        everything = ["git (single checkout)", "git worktree", "vepo", "git (single checkout) [noise control]"]
        data, markdown, terminal = self.run_main("proof", "--tier", "proof", "--iterations", "2")
        self.check(data, "proof", 3, everything)
        self.assertIn("Noise floor: ", markdown)
        self.assertIn("noise floor, start+edit (git (single checkout) twice)", terminal)
        self.assertEqual(self.render("proof").returncode, 0)
        rendered = self.render("proof", "--full", str(self.root / "full.md"))
        self.assertIn("Noise floor (same tool twice)", rendered.stdout)
        full = (self.root / "full.md").read_text()
        self.assertIn("| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS |", full)
        self.assertIn("Noise floor: ", full)
        self.assertIn("is in `meta.tool_order` of the results file", full)

        data, _, _ = self.run_main("explore", "--tier", "explore")
        self.check(data, "explore", 1, ["vepo", "vepo [noise control]"])

        # Compare: first run measures everything, the second only vepo, twice.
        # Nothing stored: compare measures everything itself. Then a proof run is asked to store.
        own_store = ("--baselines", str(self.root / "compare-baselines"))
        data, _, _ = self.run_main("compare1", "--tier", "compare", "--iterations", "2", *own_store)
        self.check(data, "compare", 3, everything)
        self.run_main("seed", "--tier", "proof", "--save-baselines", *own_store)
        data, markdown, _ = self.run_main("compare2", "--tier", "compare", "--iterations", "2", *own_store)
        self.check(data, "compare", 3, ["vepo", "vepo [noise control]"])
        stored = [r for r in data["results"] if r.get("source") == "stored"]
        self.assertEqual([r["tool"] for r in stored], ["git (single checkout)", "git worktree"])
        for r in stored:
            self.assertNotIn("noise_floor_pct", r)
            self.assertIsNotNone(r["stored"]["noise_floor_pct"])
        self.assertIn("Differences under about 15% are not meaningful", markdown)


class MinimumBandTest(unittest.TestCase):
    def test_results_md_does_not_call_two_percent_a_difference_when_the_floor_is_tiny(self):
        rows = [
            {"scenario": "s", "tool": "git (single checkout)", "median_ms": 100.0, "n": 7},
            {"scenario": "s", "tool": "vepo", "median_ms": 98.0, "n": 7},
            {"scenario": "s", "tool": "jj", "median_ms": 120.0, "n": 7},
            {"scenario": "s", "tool": "git (single checkout) [noise control]", "median_ms": 100.3, "n": 7,
             "noise_control_of": "git (single checkout)"},
        ]
        self.assertEqual(bench.apply_noise_floor(rows)["s"]["spread_pct"], 0.3)
        text = bench.render_markdown([dict(r, repo="r", failures=[], p25_ms=1, p75_ms=1) for r in rows])
        self.assertIn("A difference smaller than that, or than 5%, is a tie.", text)
        self.assertIn("| git (single checkout) | 100.0 ms (tie with best: under the 5% minimum band; noise floor 0.3%) |", text)
        self.assertIn("| jj | 120.0 ms (1.2× best; noise floor 0.3%) |", text)


class RendererInputsTest(unittest.TestCase):
    """Every input file is checked, not one file per repository."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def write(self, name: str, tool: str, **meta) -> str:
        row = {"repo": "vue", "scenario": "land", "n": 7, "failures": [], "median_ms": 10.0, "p25_ms": 9.0, "p75_ms": 11.0}
        if meta.get("tier") == "compare":
            row.update(source="stored", stored={"measured": "2026-12-01T00:00:00", "tier": "proof", "anchor_ms": 1.0})
        base = {"fixtures": {"vue": {"url": "u", "commit": "0" * 40, "head": "0" * 40, "tracked_files": 1}},
                "machine": {"platform": "p", "machine": "m"}, "iterations": 7, "warmup": 1, "tools": {},
                "binary": dict(CLEAN_BINARY)}
        path = self.root / name
        path.write_text(json.dumps({"meta": {**base, **meta}, "results": [dict(row, tool=tool)]}))
        return str(path)

    def render(self, *args: str) -> subprocess.CompletedProcess:
        script = Path(__file__).resolve().parent / "render_bench.py"
        return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)

    def test_one_bad_file_refuses_the_lot_in_either_order(self):
        noisy = {"noisy": True, "noisy_reasons": ["load 9.00 at start is above 4.0"]}
        bad = self.write("bad.json", "git (single checkout)", tier="compare", load=noisy)
        good = self.write("good.json", "vepo land", tier="proof", load={"noisy": False})
        full = self.root / "full.md"
        for order in ((bad, good), (good, bad)):
            p = self.render(*order, "--full", str(full))
            self.assertEqual(p.returncode, 2, order)
            self.assertIn("compare-tier run, not proof", p.stderr)
            self.assertIn("noisy run", p.stderr)
            self.assertIn("bad.json", p.stderr)
            self.assertNotIn("good.json", p.stderr)
            self.assertEqual(p.stdout, "")
            self.assertFalse(full.exists(), order)

            p = self.render(*order, "--draft", "--full", str(full))
            self.assertEqual(p.returncode, 0, p.stderr)
            for text in (p.stdout, full.read_text()):
                self.assertTrue(text.startswith("> **Exploratory, not proof: not for the README or GOAL.md.**"), order)
                self.assertIn("Differences under about 15% are not meaningful", text)
            self.assertIn("git (single checkout), stored", p.stdout)
            full.unlink()

    def test_each_kind_of_bad_file_is_enough(self):
        good = self.write("good.json", "vepo land", tier="proof")
        for name, meta, why in (
            ("explore.json", {"tier": "explore"}, "explore-tier run, not proof"),
            ("compare.json", {"tier": "compare"}, "compare-tier run, not proof"),
            ("noisy.json", {"tier": "proof", "load": {"noisy": True, "noisy_reasons": ["busy"]}}, "noisy run (busy)"),
        ):
            bad = self.write(name, "git (single checkout)", **meta)
            for order in ((bad, good), (good, bad)):
                p = self.render(*order)
                self.assertEqual(p.returncode, 2, (name, order))
                self.assertIn(why, p.stderr)

    def test_quiet_proof_files_render_together(self):
        a = self.write("a.json", "git (single checkout)", tier="proof", load={"noisy": False})
        b = self.write("b.json", "vepo land", tier="proof")
        for order in ((a, b), (b, a)):
            p = self.render(*order)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertNotIn("Exploratory", p.stdout)
            self.assertIn("| Land one line of work on main | vue |", p.stdout)
            self.assertIn("| `abc1234` | proof |", p.stdout)
            self.assertIn("- `b.json`: vepo revision `abc1234`, tier proof", p.stdout)

    def test_a_file_without_a_tier_is_not_proof(self):
        """Files from before tiers used to render as proof. They are exploratory now."""
        a = self.write("a.json", "git (single checkout)", tier="proof", load={"noisy": False})
        b = self.write("b.json", "vepo land")
        p = self.render(a, b)
        self.assertEqual(p.returncode, 2)
        self.assertIn("no tier recorded (predates tiers), not proof [", p.stderr)
        p = self.render(a, b, "--draft")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("| `abc1234` | exploratory |", p.stdout)
        self.assertIn("tier not recorded", p.stdout)

    def test_tuned_git_rows_need_a_working_monitor(self):
        """(c): a proof render refuses tuned-Git rows that ran, or may have run, without a monitor."""
        vepo = self.write("vepo.json", "vepo land", tier="proof")
        ok = self.write("ok.json", "git (tuned)", tier="proof", tuned_git={"config": {}, "fsmonitor": "watchman"})
        p = self.render(ok, vepo)
        self.assertEqual(p.returncode, 0, p.stderr)
        for name, tool, meta, why in (
            ("none.json", "git (tuned)", {"fsmonitor": "none"}, "tuned Git ran without a file-system monitor"),
            ("unrecorded.json", "git (tuned)", None, "tuned Git ran without a file-system monitor"),
            ("label.json", "git (tuned, no fsmonitor)", {"fsmonitor": "builtin"}, "ran without a file-system monitor"),
        ):
            bad = self.write(name, tool, tier="proof", tuned_git=meta)
            p = self.render(bad, vepo)
            self.assertEqual(p.returncode, 2, name)
            self.assertIn(why, p.stderr)
            self.assertEqual(self.render(bad, vepo, "--draft").returncode, 0, name)

    def test_a_failed_tuned_git_row_refuses_proof(self):
        """A tuned row whose monitor check failed has no median; it must not drop out silently."""
        vepo = self.write("vepo.json", "vepo land", tier="proof")
        path = self.root / "failed.json"
        d = json.loads(Path(self.write("failed.json", "git (tuned)", tier="proof",
                                        tuned_git={"fsmonitor": "builtin"})).read_text())
        d["results"][0].update(median_ms=None, n=0, failures=["setup: fsmonitor did not answer"])
        path.write_text(json.dumps(d))
        p = self.render(str(path), vepo)
        self.assertEqual(p.returncode, 2)
        self.assertIn("`git (tuned)` in land has no result (setup: fsmonitor did not answer)", p.stderr)

    def test_a_proof_row_needs_a_clean_vepo_revision(self):
        git = self.write("git.json", "git (single checkout)", tier="proof")
        for name, binary, why in (
            ("none.json", None, "no vepo revision recorded"),
            ("unknown.json", dict(CLEAN_BINARY, version="vepo 0.1.0 (unknown)", revision=None, dirty=None), "no vepo revision recorded"),
            ("dirty.json", dict(CLEAN_BINARY, dirty=True), "dirty tree (abc1234)"),
        ):
            bad = self.write(name, "vepo land", tier="proof", binary=binary)
            p = self.render(git, bad)
            self.assertEqual(p.returncode, 2, name)
            self.assertIn(why, p.stderr)
            p = self.render(git, bad, "--draft")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("| exploratory |", p.stdout)
            self.assertNotIn("| proof |", p.stdout)
        self.assertIn("| not recorded | exploratory |", self.render(git, self.write("n.json", "vepo land", tier="proof", binary=None), "--draft").stdout)
        self.assertIn("| `abc1234` (dirty) | exploratory |", p.stdout)

    def test_a_file_from_before_the_load_record_is_judged_by_its_start_load(self):
        git = self.write("git.json", "git (single checkout)", tier="proof")
        busy = self.write("busy.json", "vepo land", tier="proof", machine={"platform": "p", "machine": "m", "cpus": 10, "loadavg_start": [32.2, 40.9, 29.9]})
        p = self.render(git, busy)
        self.assertEqual(p.returncode, 2)
        self.assertIn("load average 32.2 at start on 10 cores (above half the cores)", p.stderr)
        calm = self.write("calm.json", "vepo land", tier="proof", machine={"platform": "p", "machine": "m", "cpus": 10, "loadavg_start": [4.3, 5.0, 6.0]})
        self.assertEqual(self.render(git, calm).returncode, 0)
        # A current run writes `load` (null without a guard session): its start load is not re-judged.
        unguarded = self.write("unguarded.json", "vepo land", tier="proof", load=None,
                               machine={"platform": "p", "machine": "m", "cpus": 4, "loadavg_start": [2.2, 1.0, 1.0]})
        p = self.render(git, unguarded)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("| `abc1234` | proof |", p.stdout)

    def test_full_tables_name_the_revision_tier_and_pinned_commit(self):
        a = self.write("a.json", "vepo land", tier="proof", fixtures={"vue": {"url": "u", "commit": "1" * 40, "head": "2" * 40, "tracked_files": 1}})
        full = self.root / "full.md"
        self.assertEqual(self.render(a, "--full", str(full)).returncode, 0)
        text = full.read_text()
        self.assertIn("`u` at `111111111111` (fixture HEAD `222222222222`)", text)
        self.assertIn("vepo revision: `abc1234`, sha256 `" + "0" * 64 + "`. Tier: proof. Proof-tier evidence.", text)


class BaselineStoreRulesTest(FakeRun):
    def entries(self) -> list[Path]:
        return sorted((self.root / "baselines").rglob("*.json"))

    def test_a_plain_proof_run_measures_no_anchor_and_stores_nothing(self):
        data, markdown, terminal = self.run_main("proof", "--tier", "proof")
        self.assertEqual(self.anchor_calls, 0)
        self.assertNotIn("baselines", data["meta"])
        self.assertFalse((self.root / "baselines").exists())
        self.assertNotIn("Anchor", markdown + terminal)

    def test_saving_is_opt_in_and_then_measures_the_anchor(self):
        data, markdown, _ = self.run_main("proof", "--tier", "proof", "--save-baselines")
        self.assertEqual(self.anchor_calls, 1)
        self.assertEqual(data["meta"]["baselines"]["saved"], ["requests/start-edit"])
        self.assertEqual(data["meta"]["baselines"]["not_saved"], {})
        self.assertEqual(len(self.entries()), 1)
        self.assertIn("Competitor results stored for later compare runs: requests/start-edit", markdown)

    def test_too_few_iterations_are_not_stored(self):
        data, _, terminal = self.run_main("short", "--tier", "proof", "--save-baselines", "--iterations", "2")
        self.assertIn("2 iterations, fewer than the 7 of a proof run", data["meta"]["baselines"]["not_saved"]["requests/start-edit"])
        self.assertIn("competitor results not stored for later compare runs: 2 iterations", terminal)
        self.assertEqual(self.entries(), [])
        # A compare run re-measures at its own 3 iterations: that is not stored either, flag or not.
        data, _, _ = self.run_main("compare", "--tier", "compare", "--save-baselines")
        self.assertIn("3 iterations", data["meta"]["baselines"]["not_saved"]["requests/start-edit"])
        data, _, _ = self.run_main("compare-plain", "--tier", "compare")
        self.assertIn("--save-baselines", data["meta"]["baselines"]["not_saved"]["requests/start-edit"])
        self.assertEqual(self.entries(), [])

    def test_a_noisy_run_is_not_stored(self):
        noisy = {"noisy": True, "noisy_reasons": ["load 9.00 at start is above 4.0"]}
        with patch.object(bench.bench_guard, "record", return_value=noisy):
            data, _, _ = self.run_main("noisy", "--tier", "proof", "--save-baselines")
        self.assertIn("noisy run (load 9.00", data["meta"]["baselines"]["not_saved"]["requests/start-edit"])
        self.assertEqual(data["meta"]["baselines"]["saved"], [])
        self.assertEqual(self.entries(), [])

    def test_refusal_rules(self):
        quiet = {"noisy": False}
        self.assertIsNone(bench.baseline_refusal(True, 7, quiet))
        self.assertIsNone(bench.baseline_refusal(True, 9, None))  # imported, no load record
        self.assertIn("--save-baselines", bench.baseline_refusal(False, 7, quiet))
        self.assertIn("fewer than the 7", bench.baseline_refusal(True, 6, quiet))
        self.assertIn("noisy", bench.baseline_refusal(True, 7, {"noisy": True, "noisy_reasons": ["x"]}))

    def test_a_competitor_missing_from_the_stored_entry_is_reported(self):
        self.fail_tool = "git worktree"
        seed, _, _ = self.run_main("seed", "--tier", "proof", "--save-baselines")
        self.assertEqual(json.loads(self.entries()[0].read_text())["failed"], ["git worktree"])
        data, markdown, terminal = self.run_main("compare", "--tier", "compare")
        self.assertEqual([r["tool"] for r in data["results"] if r.get("source") == "stored"], ["git (single checkout)"])
        self.assertEqual(data["meta"]["baselines"]["omitted"], {"requests/start-edit": ["git worktree"]})
        self.assertIn("no stored result for git worktree; missing from this comparison", terminal)
        self.assertIn("No stored result for `git worktree` in requests/start-edit", markdown)

    def test_saving_needs_a_run_that_measures_every_tool(self):
        for args in (["--tier", "explore", "--save-baselines"],
                     ["--tier", "proof", "--save-baselines", "--slot-focus", "--scenarios", "open1"]):
            with patch.object(sys, "argv", ["bench", "--vepo", "vepo", *args]), \
                    contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as caught:
                bench.main()
            self.assertEqual(caught.exception.code, 2)
            self.assertIn("--save-baselines needs", err.getvalue())

    def test_store_key_covers_the_sampler_and_paths_are_written_with_tilde(self):
        import hashlib
        here = Path(__file__).resolve().parent
        both = (here / "git_workflow_bench.py").read_bytes() + (here / "proc_sampler.py").read_bytes()
        self.assertEqual(bench.HARNESS_VERSION, hashlib.sha256(both).hexdigest()[:12])
        home_store = Path.home() / ".cache" / "vepo-bench" / "baselines"
        with patch.object(bench, "BaselineStore") as store:
            store.return_value.dir = home_store / "abc"
            store.return_value.lookup.return_value = (None, "nothing stored for this machine")
            data, _, _ = self.run_main("tilde", "--tier", "compare")
        self.assertEqual(data["meta"]["baselines"]["dir"], "~/.cache/vepo-bench/baselines/abc")
        self.assertNotIn(str(Path.home()), json.dumps(data["meta"]["baselines"]))


class RequiredBinaryTest(unittest.TestCase):
    """CI sets VEPO_BENCH_REQUIRE_BINARY=1 so the end-to-end tier tests can't be skipped."""

    def run_tiers(self, **env) -> subprocess.CompletedProcess:
        script = Path(__file__).resolve().parent / "test_bench_tiers.py"
        clean = {k: v for k, v in os.environ.items() if k != "VEPO_BENCH_REQUIRE_BINARY"}
        return subprocess.run([sys.executable, str(script), "TierTest"], capture_output=True, text=True,
                              env={**clean, "VEPO_BIN": "/nonexistent/vepo", **env})

    def test_a_missing_binary_skips_by_default_and_fails_when_required(self):
        p = self.run_tiers()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("skipped", p.stderr)
        p = self.run_tiers(VEPO_BENCH_REQUIRE_BINARY="1")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("there is no vepo binary at /nonexistent/vepo", p.stderr)


class ArchivedResultsTest(unittest.TestCase):
    """Result files already published under docs/benchmarks keep rendering, as exploratory:
    none records a tier or the vepo revision."""

    def test_archived_results_render_only_as_exploratory(self):
        root = Path(__file__).resolve().parent.parent / "docs" / "benchmarks"
        files = sorted((root / "2026-12-12").glob("*/*.json")) + [root / "2026-12-14-quiet" / "linux.json"]
        self.assertGreaterEqual(len(files), 7)
        script = Path(__file__).resolve().parent / "render_bench.py"
        with tempfile.TemporaryDirectory() as tmp:
            for f in files:
                full = Path(tmp) / "full.md"
                p = subprocess.run([sys.executable, str(script), str(f), "--full", str(full)], capture_output=True, text=True)
                self.assertEqual(p.returncode, 2, f"{f}: legacy results must not render as proof")
                self.assertIn("no tier recorded", p.stderr)
                p = subprocess.run([sys.executable, str(script), str(f), "--draft", "--full", str(full)], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, f"{f}: {p.stderr}")
                self.assertIn("| Operation | Repo |", p.stdout)
                self.assertIn("| Tool | Median |", full.read_text())
                self.assertNotIn("| proof |", p.stdout)
                self.assertNotIn("vepo new (no directory)", p.stdout)

    def test_committed_summaries_match_the_renderer(self):
        """The summaries under docs/benchmarks are regenerated from their raw files, not edited by hand."""
        script = Path(__file__).resolve().parent / "render_bench.py"
        for folder, inputs in (("2026-12-12/macos", ["linux.json", "requests.json", "vue.json"]),
                               ("2026-12-12/linux", ["linux.json", "requests.json", "vue.json"]),
                               ("2026-12-14-quiet", ["linux.json", "vue-open.json"]),
                               ("2026-12-14-cloud-linux", ["linux/results.json", "small/results.json"]),
                               ("2026-12-14-everyday-linux", ["vue.json", "linux.json", "chromium.json"])):
            root = Path(__file__).resolve().parent.parent / "docs" / "benchmarks" / folder
            p = subprocess.run([sys.executable, str(script), *inputs, "--draft"], cwd=root, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout, (root / "summary.md").read_text() + "\n", folder)


class SummaryRowsTest(unittest.TestCase):
    """The summary compares like with like."""

    def table(self, scenario: str, tools: dict[str, float]) -> str:
        import render_bench
        return render_bench.summary([dict(scenario=scenario, repo="r", tool=t, median_ms=ms) for t, ms in tools.items()], set())

    def row(self, text: str, label: str) -> str:
        return next(line for line in text.splitlines() if line.startswith(f"| {label} | r |"))

    def test_open_uses_a_cold_slot_never_a_delta_without_a_directory(self):
        text = self.table("open 4", {"git worktree (sparse: lib/)": 1570.0, "vepo new (no directory)": 38.0,
                                     "vepo slot (cold pool)": 14240.0, "vepo slot (warm pool)": 1480.0,
                                     "vepo slot (lazy trial, cold)": 900.0})
        self.assertNotIn("vepo new", text)
        self.assertNotIn("lazy trial", text)
        cold = self.row(text, "Open 4 runnable directories")
        self.assertIn("14.24 s (vepo slot (cold pool))", cold)
        self.assertIn("9.1× slower", cold)
        warm = self.row(text, "Reopen 4 directories from a warm Slot pool")
        self.assertIn("1.48 s (vepo slot (warm pool))", warm)

    def test_a_warm_index_is_a_repeat_query_not_a_first_query(self):
        text = self.table("search literal", {"ripgrep": 449.0, "vepo grep (cold index)": 632.0, "vepo grep (warm index)": 84.0})
        first = self.row(text, "Search, first query (literal; cold index)")
        self.assertIn("632.0 ms (vepo grep (cold index))", first)
        self.assertIn("1.4× slower", first)
        repeat = self.row(text, "Search, repeat query (literal; warm index)")
        self.assertIn("84.0 ms (vepo grep (warm index))", repeat)
        self.assertIn("**5.3× faster**", repeat)

    def test_a_scenario_without_the_variant_has_no_row_for_it(self):
        text = self.table("open 1", {"git worktree": 50.0, "vepo new (no directory)": 3.0})
        self.assertNotIn("| Open 1 runnable directory |", text)
        self.assertNotIn("| Reopen", text)


class FixturePinTest(unittest.TestCase):
    """Fixtures are checked out at the configured commit, and results say which one."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "src"
        self.src.mkdir()
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run([*git, "init", "-q", "-b", "main"], cwd=self.src, check=True)
        subprocess.run(["git", "config", "uploadpack.allowAnySHA1InWant", "true"], cwd=self.src, check=True)
        self.commits = []
        for n in (1, 2):
            (self.src / "a.py").write_text(f"def alpha():\n    return 1\n\n\ndef beta():\n    return 2\n# {n}\n")
            subprocess.run(["git", "add", "."], cwd=self.src, check=True)
            subprocess.run([*git, "commit", "-qm", f"c{n}"], cwd=self.src, check=True)
            self.commits.append(self.head(self.src))
        self.fx = bench.Fixture(name="tiny", url=self.src.as_uri(), commit=self.commits[0],
                                edit_a=bench.Edit("a.py", "    return 1\n", "    return 10\n"),
                                edit_b=bench.Edit("a.py", "    return 2\n", "    return 20\n"), literal="alpha", regex="def")
        self.cache = self.root / "fixtures"

    def head(self, repo: Path) -> str:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()

    def test_the_pinned_commit_is_checked_out_and_recorded(self):
        self.assertNotEqual(*self.commits)
        repo = bench.ensure_fixture(self.fx, self.cache)
        self.assertEqual(self.head(repo), self.commits[0])
        rec = bench.fixture_record(self.fx, repo)
        self.assertEqual((rec["url"], rec["commit"], rec["pinned"], rec["head"]), (self.fx.url, self.commits[0], True, self.commits[0]))
        self.assertEqual(rec["tracked_files"], 1)

    def test_a_cached_fixture_at_another_commit_is_prepared_again(self):
        bench.ensure_fixture(self.fx, self.cache)
        moved = bench.dataclasses.replace(self.fx, commit=self.commits[1])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            repo = bench.ensure_fixture(moved, self.cache)
        self.assertIn("not at the pinned commit", out.getvalue())
        self.assertEqual(self.head(repo), self.commits[1])
        self.assertEqual(bench.fixture_record(moved, repo)["commit"], self.commits[1])
        # The same commit again reuses the prepared fixture.
        with contextlib.redirect_stdout(io.StringIO()) as out:
            bench.ensure_fixture(moved, self.cache)
        self.assertEqual(out.getvalue(), "")

    def test_an_old_ok_marker_is_accepted_only_at_the_pinned_commit(self):
        repo = bench.ensure_fixture(self.fx, self.cache)
        (repo / bench.FIXTURE_MARKER).write_text("ok\n")
        self.assertTrue(bench.cached_fixture_matches(self.fx, repo))
        self.assertFalse(bench.cached_fixture_matches(bench.dataclasses.replace(self.fx, commit=self.commits[1]), repo))
        bench.ensure_fixture(self.fx, self.cache)
        self.assertEqual(bench.fixture_base(repo), {"url": self.fx.url, "commit": self.commits[0]})

    def test_an_unpinned_fixture_records_the_tip_it_took(self):
        loose = bench.dataclasses.replace(self.fx, commit=None)
        repo = bench.ensure_fixture(loose, self.cache)
        rec = bench.fixture_record(loose, repo)
        self.assertEqual((rec["commit"], rec["pinned"]), (self.commits[1], False))

    def test_pin_overrides_the_configured_commit(self):
        with patch.dict(bench.FIXTURES, {"tiny": self.fx}):
            bench.apply_pins([f"tiny={self.commits[1]}"])
            self.assertEqual(bench.FIXTURES["tiny"].commit, self.commits[1])
            for bad in ("tiny=abc", "nope=" + "0" * 40):
                with self.assertRaises(SystemExit):
                    bench.apply_pins([bad])

    def test_every_configured_fixture_is_pinned(self):
        for fx in bench.FIXTURES.values():
            self.assertRegex(fx.commit or "", r"^[0-9a-f]{40}$", fx.name)


class PublishableBinaryTest(unittest.TestCase):
    def test_a_run_says_when_its_binary_cannot_be_published(self):
        self.assertIsNone(bench.unpublishable_binary(CLEAN_BINARY))
        self.assertIn("no revision", bench.unpublishable_binary(dict(CLEAN_BINARY, revision=None, version="vepo 0.1.0 (unknown)")))
        self.assertIn("dirty tree", bench.unpublishable_binary(dict(CLEAN_BINARY, dirty=True)))



class TunedGitMonitorTest(unittest.TestCase):
    """(a), (b): tuned rows never run silently untuned."""

    def tuned(self, kind: str, repo: Path | None = None) -> "bench.TunedGit":
        tg = object.__new__(bench.TunedGit)
        tg.kind, tg.repo, tg.wm, tg.env = kind, repo, None, dict(os.environ)
        return tg

    def test_rows_without_a_monitor_say_so(self):
        self.assertEqual(self.tuned("builtin").tool(), "git (tuned)")
        self.assertEqual(self.tuned("watchman").tool("sparse: lib/"), "git (tuned, sparse: lib/)")
        self.assertEqual(self.tuned("none").tool(), "git (tuned, no fsmonitor)")
        self.assertEqual(self.tuned("none").tool("sparse: lib/"), "git (tuned, sparse: lib/, no fsmonitor)")
        self.assertEqual(bench.family("git (tuned, no fsmonitor)"), "git-tuned")

    def test_trace_must_show_the_monitor_answering(self):
        hook_ok = "refresh fsmonitor\nfsmonitor process 'hook' returned success\nwrite fsmonitor extension successful 'c:1'\n"
        builtin_ok = "read fsmonitor extension successful 'builtin:0.1:0'\nrefresh fsmonitor\n"
        self.assertIsNone(bench.fsmonitor_trace_problem("watchman", hook_ok))
        self.assertIsNone(bench.fsmonitor_trace_problem("builtin", builtin_ok))
        self.assertIn("failed", bench.fsmonitor_trace_problem("watchman", hook_ok.replace("success\n", "failure\n", 1)))
        self.assertIsNotNone(bench.fsmonitor_trace_problem("watchman", "write fsmonitor extension successful 'c:1'\n"))
        self.assertIsNotNone(bench.fsmonitor_trace_problem("builtin", ""))
        self.assertIsNotNone(bench.fsmonitor_trace_problem("builtin", builtin_ok + "remove fsmonitor\n"))
        self.assertIsNotNone(bench.fsmonitor_trace_problem("watchman", hook_ok + "write fsmonitor extension successful ''\n"))

    def test_verify_fails_when_the_daemon_is_down(self):
        tg = self.tuned("builtin", Path("."))
        tg.git = Mock(return_value=Mock(returncode=1, stdout="", stderr="fsmonitor-daemon is not watching"))
        with self.assertRaisesRegex(RuntimeError, "fsmonitor daemon not running"):
            tg.verify()

    def test_builtin_daemon_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "r"
            bench.sh(["git", "init", "-q", str(repo)], Path(tmp))
            if bench.fsmonitor_kind(repo) != "builtin":
                self.skipTest("no builtin fsmonitor daemon in this Git")
            (repo / "a").write_text("a\n")
            bench.sh(["git", "add", "a"], repo)
            bench.sh(["git", *bench.GIT_ID, "commit", "-qm", "a"], repo)
            bench.sh(["git", "config", "core.fsmonitor", "true"], repo)
            tg = self.tuned("builtin", repo)
            try:
                tg.sync(repo)
                tg.git("status")
                tg.git("status")
                tg.verify(repo)
                tg.restart(repo)  # stops the daemon
                with self.assertRaises(RuntimeError):
                    tg.git("config", "core.fsmonitor", "false")
                    tg.verify(repo)
            finally:
                tg.git("fsmonitor--daemon", "stop", check=False)


if __name__ == "__main__":
    unittest.main()
