import tempfile
import unittest
from pathlib import Path

from git_workflow_bench import Env, FIXTURES
from slot_research import SOURCE, fixture, leaderboard, subset


class ResearchTest(unittest.TestCase):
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

    def test_primitive_over_budget_blocks_promotion(self):
        data = dict(stage="explore", tracked=1000, machine=dict(platform="test"), setup_ms=5,
                    reused=False, builds=[], failures=[], samples=[
                        dict(method="lazy", open_ms=1200, read_ms=1, compile_ms=100, scan_ms=50,
                             total_ms=1351, git_ms=20, disk_mb=0.1, mount_ms=1100)])
        self.assertIn("mount alone exceeds budget", leaderboard(data, 720))
        self.assertNotIn("exceeds budget", leaderboard(data, 1300))


if __name__ == "__main__":
    unittest.main()
