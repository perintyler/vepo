"""Exercise the workload oracle against real commits in disposable repositories."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from agent_workload_bench import build_tasks, create_fixture_repo
from agent_workload_verify import verify_result


class WorkloadResult(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "fixture"
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": tmp.name,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
        }
        create_fixture_repo(self.repo, 1, self.env)
        self.base = self.git("rev-parse", "HEAD")
        self.tasks = build_tasks(21)

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args], cwd=self.repo, env=self.env, text=True
        ).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "result")
        return self.git("rev-parse", "HEAD")

    def verify(self, *accepted):
        ids = [f"cand-{i:02d}" for i in accepted]
        return verify_result(self.repo, self.base, self.tasks, ids, self.env)

    def replace(self, name, old, new):
        path = self.repo / name
        text = path.read_text()
        self.assertEqual(text.count(old), 1)
        path.write_text(text.replace(old, new))

    def test_git_batch_does_not_commit_on_failed_check(self):
        from agent_workload_bench import integrate_git_batch
        (self.repo / "src/mod_0.ts").write_text("// BROKEN_CANDIDATE")
        pin = self.commit()
        self.git("reset", "--hard", self.base)
        with self.assertRaises(subprocess.CalledProcessError) as failed:
            integrate_git_batch(self.repo, self.env, [pin])
        self.assertEqual(failed.exception.returncode, 23)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)

    def test_git_batch_fails_on_conflicting_commits(self):
        from agent_workload_bench import integrate_git_batch
        pins = []
        for replacement in ("{ a, b }", "{ a, c }"):
            self.replace("src/imports.ts", "{ a }", replacement)
            pins.append(self.commit())
            self.git("reset", "--hard", self.base)
        with self.assertRaises(subprocess.CalledProcessError) as failed:
            integrate_git_batch(self.repo, self.env, pins)
        self.assertEqual(failed.exception.cmd[:2], ["git", "cherry-pick"])
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)

    def test_partial_result_with_reordered_independent_edits(self):
        self.replace("src/imports.ts", "{ a }", "{ a, c, b }")
        settings = self.repo / "settings.json"
        obj = json.loads(settings.read_text())
        obj["tasks"].update(bench="true", lint="true")
        settings.write_text(json.dumps(obj, indent=2) + "\n")
        self.replace("src/math.ts", "return a + b;", "return (a + b) | 0;")
        self.replace("config.toml", "beta=false", "beta=true")
        # Two candidates append to the same module. Both must survive.
        first, second = self.tasks[10], self.tasks[20]
        self.assertEqual(first["file"], second["file"])
        with (self.repo / first["file"]).open("a") as dest:
            dest.write(second["text"] + first["text"])
        self.assertEqual(self.commit(), self.verify(0, 2, 3, 4, 5, 7, 10, 20))

    def test_complete_valid_result(self):
        self.replace("src/imports.ts", "{ a }", "{ a, b, c }")
        self.replace(
            "settings.json",
            '"test": "sh test.sh"',
            '"test": "sh test.sh", "lint": "true", "bench": "true"',
        )
        for i in (0, 1, 6, 7):
            task = self.tasks[i]
            self.replace(task["file"], task["old"], task["new"])
        for task in self.tasks[10:]:
            with (self.repo / task["file"]).open("a") as dest:
                dest.write(task["text"])
        valid = [i for i, task in enumerate(self.tasks) if not task.get("should_fail")]
        self.assertEqual(self.commit(), self.verify(*valid))

    def test_batch_preserves_empty_and_binary_blobs(self):
        (self.repo / "empty").write_bytes(b"")
        binary = b"\x00\xff\n" + b"a" * 40 + b" blob 0\n\n\x80"
        for name in ("first.bin", "duplicate.bin"):
            (self.repo / name).write_bytes(binary)
        self.base = self.commit()
        self.replace("config.toml", "alpha=false", "alpha=true")
        self.assertEqual(self.commit(), self.verify(6))

    def test_malformed_batch_responses_are_rejected(self):
        from unittest.mock import patch

        run = subprocess.run

        def corrupt_batch(cmd, **kwargs):
            result = run(cmd, **kwargs)
            if "cat-file" in cmd and "--batch" in cmd:
                self.assertEqual(result.returncode, 0)
                # Corrupt real Git output without assuming a request order.
                header, payload = result.stdout.split(b"\n", 1)
                size = int(header.split()[-1])
                self.assertGreater(size, 0)
                result.stdout = corrupt(header, payload, size)
            return result

        cases = {
            "missing header": lambda h, p, n: b"",
            "missing size": lambda h, p, n: h.rsplit(b" ", 1)[0] + b"\n" + p,
            "wrong object": lambda h, p, n: b"0" + h + b"\n" + p,
            "wrong type": lambda h, p, n: h.replace(b" blob ", b" tree ") + b"\n" + p,
            "signed size": lambda h, p, n: h.replace(b" blob ", b" blob +") + b"\n" + p,
            "invalid size": lambda h, p, n: h + b"x\n" + p,
            "partial header": lambda h, p, n: h,
            "partial blob": lambda h, p, n: h + b"\n" + p[:n - 1],
            "missing separator": lambda h, p, n: h + b"\n" + p[:n],
            "missing next response": lambda h, p, n: h + b"\n" + p[:n + 1],
            "missing final separator": lambda h, p, n: h + b"\n" + p[:-1],
            "trailing bytes": lambda h, p, n: h + b"\n" + p + b"\x00",
        }
        with patch.object(subprocess, "run", corrupt_batch):
            for case, corrupt in cases.items():
                with self.subTest(case=case), self.assertRaises(RuntimeError):
                    self.verify()

    def test_missing_tracked_file(self):
        (self.repo / "package.json").unlink()
        self.commit()
        with self.assertRaises(RuntimeError):
            self.verify()

    def test_claimed_ids_must_be_unique_known_successes(self):
        self.replace("config.toml", "alpha=false", "alpha=true")
        self.commit()
        self.verify(6)
        for ids in [(6, 6), (6, 99), (6, 8)]:
            with self.subTest(ids=ids), self.assertRaises(RuntimeError):
                self.verify(*ids)

    def test_claims_must_match_all_and_only_committed_effects(self):
        self.replace("src/math.ts", "return a + b;", "return (a + b) | 0;")
        self.commit()
        self.verify(0)
        for ids in [(0, 1), (), (1,)]:
            with self.subTest(ids=ids), self.assertRaises(RuntimeError):
                self.verify(*ids)

    def test_dirty_checkout_cannot_complete_an_incomplete_commit(self):
        self.replace("config.toml", "alpha=false", "alpha=true")
        self.commit()
        self.replace("config.toml", "beta=false", "beta=true")
        for ids in [(6,), (6, 7)]:
            with self.subTest(ids=ids), self.assertRaises(RuntimeError):
                self.verify(*ids)
        self.git("add", "config.toml")
        with self.assertRaises(RuntimeError):
            self.verify(6)

    def test_unexpected_untracked_source(self):
        self.assertEqual(self.verify(), self.base)
        (self.repo / "src/extra.ts").write_text("untracked\n")
        with self.assertRaises(RuntimeError):
            self.verify()

    def test_extra_tracked_content_or_mode_change(self):
        self.replace("config.toml", "alpha=false", "alpha=true")
        self.git("add", "config.toml")
        self.git("update-index", "--chmod=-x", "test.sh")
        self.git("commit", "-qm", "changed script mode")
        with self.assertRaises(RuntimeError):
            self.verify(6)
        self.git("update-index", "--chmod=+x", "test.sh")
        (self.repo / "src/extra.ts").write_text("extra\n")
        self.commit()
        with self.assertRaises(RuntimeError):
            self.verify(6)

    def test_import_markers_are_not_enough(self):
        path = self.repo / "src/imports.ts"
        original = path.read_text()
        for invalid in [
            original + "// , b, c\n",
            original.replace("{ a }", "{ a, b, b, c }"),
            original.replace("{ a }", "{ a, b, c "),
            original.replace("{ a }", "{ a, b, c }").replace("./lib", "./other"),
        ]:
            path.write_text(invalid)
            self.commit()
            with self.subTest(source=invalid), self.assertRaises(RuntimeError):
                self.verify(2, 3)

    def test_duplicate_json_key_is_not_a_single_effect(self):
        self.replace(
            "settings.json", '"test": "sh test.sh"',
            '"test": "sh test.sh", "lint": "false", "lint": "true"',
        )
        self.commit()
        with self.assertRaises(RuntimeError):
            self.verify(4)

    def test_duplicate_append_is_not_a_single_effect(self):
        task = self.tasks[10]
        with (self.repo / task["file"]).open("a") as dest:
            dest.write(task["text"] * 2)
        self.commit()
        with self.assertRaises(RuntimeError):
            self.verify(10)

    def test_failure_cannot_land_even_in_an_unrelated_module(self):
        self.replace("config.toml", "alpha=false", "alpha=true")
        with (self.repo / "src/mod_11.ts").open("a") as dest:
            dest.write(self.tasks[8]["text"])
        self.commit()
        with self.assertRaises(RuntimeError):
            self.verify(6)



class WorkloadAccounting(unittest.TestCase):
    def test_distinguishes_worker_errors_from_fixture_failures(self):
        from agent_workload_bench import solo_passed
        rejected = build_tasks(10)[8]
        self.assertFalse(solo_passed(rejected, subprocess.CompletedProcess([], 23)))
        for rc in (0, 1, 127):
            with self.assertRaises(RuntimeError):
                solo_passed(rejected, subprocess.CompletedProcess([], rc, stderr="unexpected"))

    def test_git_batch_integrates_only_passing_workers(self):
        from agent_workload_bench import bench_pooled_worktree_workload, clean_env, disjoint_tasks
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            create_fixture_repo(repo, 1, clean_env(Path(tmp)))
            tasks = disjoint_tasks(10)
            result = bench_pooled_worktree_workload(
                repo, [tasks[i] for i in (0, 8, 1, 9)], 2, "shared-clones", "batch"
            )
            self.assertTrue(result["complete"])
            self.assertEqual(result["accepted_ids"], ["cand-00", "cand-01"])
            self.assertEqual(result["solo_failed_ids"], ["cand-08", "cand-09"])
            self.assertFalse(result["publication_verified"])

    def test_partial_score_counts_only_integrated_edits(self):
        from agent_workload_bench import bench_pooled_worktree_workload, clean_env
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            create_fixture_repo(repo, 1, clean_env(Path(tmp)))
            # Two edits on the same import line conflict in ordinary Git.
            tasks = build_tasks(10)
            result = bench_pooled_worktree_workload(
                repo, [tasks[i] for i in (2, 3, 8)], 1, "shared-clones"
            )
            self.assertEqual(result["verified_present"], 1)
            self.assertEqual(result["valid_total"], 2)
            self.assertEqual(result["solo_failed_ids"], ["cand-08"])
            self.assertEqual(result["conflict_ids"], ["cand-03"])
            self.assertFalse(result["complete"])
            self.assertFalse(result["publication_verified"])
            self.assertAlmostEqual(result["attempts_per_min"], result["verified_per_min"] * 3, delta=0.21)


if __name__ == "__main__":
    unittest.main()
