import argparse
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from git_workflow_bench import Case, Env, FIXTURES, run_cases, scenario_open_n, scenario_start_edit
from slot_lifecycle_bench import measured, nearest, resume, selection
from slot_research import SOURCE, fixture, leaderboard, subset


class ResearchTest(unittest.TestCase):
    def test_resume_uses_only_whole_rounds_with_matching_inputs(self):
        fields = dict(signature="same", methods=["lazy", "graph"], expected="digest", tools={}, target="oid")
        old = dict(fields, samples=[1, 2, 3], machine={}, completed=1, failures=["bad"], builds=[])
        new = dict(fields, iterations=3)
        resume(old, new)
        self.assertEqual(new["samples"], [1, 2])
        self.assertEqual(new["history"][0]["partial"], [3])
        self.assertEqual(new["history"][0]["failures"], ["bad"])
        for field in fields:
            with self.assertRaises(ValueError):
                resume(old, dict(new, **{field: "changed"}))
        self.assertEqual(selection("lazy,graph,sparse"), ["lazy", "graph", "sparse"])
        for invalid in ("lazy,lazy", "other", ""):
            with self.assertRaises(argparse.ArgumentTypeError):
                selection(invalid)

    def test_focus_skips_expensive_setup_and_retains_controls(self):
        with tempfile.TemporaryDirectory() as tmp, patch("shutil.which", return_value="installed"):
            root = Path(tmp)
            fx = FIXTURES["linux"]
            path = root / fx.edit_a.path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(fx.edit_a.old)
            e = Env(fx, root, root / "scratch", Path("/usr/bin/true"))
            e.slot_focus = True
            e.copy = Mock(return_value=root)
            e.clove_init = Mock()
            e.v = Mock()
            cases = scenario_open_n(e, 4) + scenario_start_edit(e)
            self.assertEqual([c.args[0] for c in e.copy.call_args_list],
                             ["sparse-open4", "clove-open4", "vepo-open4", "git", "sparse", "clove", "vepo"])
            self.assertIn("git (single checkout)", {case.tool for case in cases})
            self.assertEqual(sum(case.tool == "clove" for case in cases), 2)

    def test_checkpoints_follow_verified_rounds_and_exclude_warmup(self):
        history = []
        case = Case("test", "dummy", dict, lambda _: [], lambda _: None, lambda _: None)
        run_cases([case], 3, 1, lambda n: history.append((n, len(case.samples))))
        self.assertEqual(history, [(1, 1), (2, 2), (3, 3)])

    def test_scales_keep_workload_and_are_nested(self):
        entries = [b"mode hash\tlib/a"] + [f"mode hash\tsrc/{i}".encode() for i in range(10010)]
        small = subset(entries, 1000)
        medium = subset(entries[::-1], 10000)
        self.assertIn(entries[0], small)
        self.assertEqual(len(small), 1000)
        self.assertEqual(len(medium), 10000)
        self.assertLess(set(small), set(medium))

    def test_private_fixture_is_reusable_and_pinned(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            pristine = root / "linux"
            (pristine / SOURCE).parent.mkdir(parents=True)
            (pristine / SOURCE).write_text("this file is generated\n")
            (pristine / "README").write_text("hi\n")
            (pristine / "TEST").write_text("test\n")
            e = Env(FIXTURES["linux"], pristine, root / "scratch", Path("/usr/bin/true"))
            e.git(pristine, "init", "-q", "-b", "main")
            e.git(pristine, "add", ".")
            e.git(pristine, "commit", "-qm", "fixture")
            (pristine / ".git/shallow").write_text(e.git(pristine, "rev-parse", "HEAD").stdout)
            for size in ("2", "full"):
                repo, info, modified, reused = fixture(e, root / "inputs", size)
                self.assertFalse(reused)
                self.assertEqual((repo / ".git/objects/info/alternates").read_text().strip(),
                                 str(pristine / ".git/objects"))
                self.assertEqual((repo / ".git/shallow").read_bytes(), (pristine / ".git/shallow").read_bytes())
                self.assertEqual(info["tracked"], 2 if size == "2" else 3)
                self.assertEqual((repo / SOURCE).read_text(), modified)
                self.assertEqual(e.git(repo, "rev-parse", "HEAD^").stdout.strip(), info["parent"])
                self.assertEqual(fixture(e, root / "inputs", size), (repo, info, modified, True))
                (repo / SOURCE).write_text("contamination")
                with self.assertRaises(RuntimeError):
                    fixture(e, root / "inputs", size)
            self.assertEqual((pristine / SOURCE).read_text(), "this file is generated\n")

    def test_nearest_snapshot_searches_both_parents(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            e = Env(FIXTURES["linux"], repo, repo / "env", Path("/usr/bin/true"))

            def git(*cmd):
                return e.git(repo, *cmd).stdout.strip()

            git("init", "-q", "-b", "main")
            def commit(name, *parents):
                (repo / "tracked").write_text(name)
                git("add", "tracked")
                tree = git("write-tree")
                args = [arg for parent in parents for arg in ("-p", parent)]
                return git("commit-tree", tree, *args, "-m", name), tree

            base, old = commit("base")
            first, _ = commit("first", base)
            second, near = commit("second", base)
            merge, head = commit("merged", first, second)
            self.assertEqual(nearest(repo, merge, {old, near}, e.env), (near, 1))
            self.assertEqual(nearest(repo, merge, {head, near}, e.env), (head, 0))
            self.assertIsNone(nearest(repo, merge, set(), e.env))

    def test_per_command_rss_and_output(self):
        row = {}
        self.assertEqual(measured(Path.cwd(), os.environ, row, "probe", "git", "--version").split()[0], b"git")
        self.assertGreater(row["probe_rss_mb"], 0)

    def test_primitive_over_budget_blocks_promotion(self):
        data = dict(stage="explore", tracked=1000, machine=dict(platform="test"), setup_ms=5,
                    reused=False, builds=[], failures=[], samples=[
                        dict(method="lazy", open_ms=1200, read_ms=1, compile_ms=100, scan_ms=50,
                             total_ms=1351, git_ms=20, disk_mb=0.1, mount_ms=1100)])
        self.assertIn("mount alone exceeds budget", leaderboard(data, 720))
        self.assertNotIn("exceeds budget", leaderboard(data, 1300))


if __name__ == "__main__":
    unittest.main()
