"""Tiny candidate fixtures. Free-space readings are synthetic, never benchmarks."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_candidate_storage as storage  # noqa: E402


class OperationDecoding(unittest.TestCase):
    # A Zstandard frame for eight copies of {"tier":"Blob"} in a JSON array.
    frame = bytes.fromhex("28b52ffd2081cd0000905b7b2274696572223a22426c6f62227d2c5d0100d9a47309")
    rows = [{"tier": "Blob"}] * 8

    def test_compressed_operations(self):
        try:
            from compression import zstd  # noqa: F401
        except ImportError:
            if not storage.shutil.which("zstd"):
                self.skipTest("no local Zstandard decoder")
        self.assertEqual(storage.decode_ops(self.frame), self.rows)

    def test_cli_fallback_decodes_stdout(self):
        payload = b"[" + b",".join([b'{"tier":"Blob"}'] * 8) + b"]"
        with patch.dict(sys.modules, {"compression": None, "compression.zstd": None}), \
                patch.object(storage.shutil, "which", return_value="/mock/zstd"), \
                patch.object(subprocess, "check_output", return_value=payload) as decode:
            self.assertEqual(storage.decode_ops(self.frame), self.rows)
            decode.assert_called_once_with(["/mock/zstd", "-dq"], input=self.frame)

    def test_only_compressed_operations_require_a_decoder(self):
        with patch.dict(sys.modules, {"compression": None, "compression.zstd": None}), \
                patch.object(storage.shutil, "which", return_value=None):
            self.assertEqual(storage.decode_ops('{"set":{}}'), {"set": {}})
            self.assertEqual(storage.decode_ops(b"[]"), [])
            with self.assertRaisesRegex(RuntimeError, r"compression\.zstd.*zstd CLI"):
                storage.decode_ops(self.frame)


class CandidateStorage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        self.root = home / "measurement"
        self.root.mkdir()
        self.repo = home / "source"
        self.repo.mkdir()
        self.env = dict(PATH=os.environ["PATH"], HOME=str(home), GIT_CONFIG_NOSYSTEM="1")

        self.git("init", "-q", "-b", "main")
        self.path = "src/run.sh"
        self.script = self.repo / self.path
        self.script.parent.mkdir()
        self.script.write_bytes(b"#!/bin/sh\nexit 0\n")
        self.script.chmod(0o755)
        (self.repo / "keep").write_bytes(b"unchanged\n")
        (self.repo / "tiny.rs").write_text("pub fn answer() -> usize { 0 }\n")
        (self.repo / "repeated").write_text("aaa 2\n")
        self.git("add", ".")
        self.base = self.git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                             "commit-tree", self.git("write-tree"), "-m", "base")
        self.git("update-ref", "HEAD", self.base)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def check_arm(self, arm, binary="vepo"):
        # Construct full expected trees with Git's ordinary index, independently
        # of the diagnostic. Each candidate starts from the same executable.
        original = self.script.read_bytes()
        expected = []
        for i in (1, 2):
            self.script.write_bytes(original + f"\n# candidate {i}\n".encode())
            self.git("add", self.path)
            expected.append(self.git("write-tree"))
        # Neither the current index nor uncommitted bytes define the base.
        self.script.write_bytes(b"local change\n")
        # Git must retain candidates at sampling time. Vepo should not be
        # charged for extra Git exports created solely to verify its Deltas.
        def refs():
            return self.git("-C", str(self.root / "repo"), "for-each-ref",
                            "--format=%(refname)", "refs/heads/candidate-*").splitlines()

        phases = []

        def sample(root):
            self.assertEqual(root, self.root)
            phases.append(refs())
            return (10000, 8100, 8123)[len(phases) - 1]

        with patch.object(storage, "sample", sample):
            report = storage.run(self.root, arm, self.repo, self.base, self.path, 2, vepo=binary)
        retained = ["refs/heads/candidate-1", "refs/heads/candidate-2"]
        self.assertEqual(phases, [[], [], retained if arm == "git" else []])
        self.assertEqual(refs(), retained)
        self.assertIs(report["checkpoint_vepo"], False)
        self.assertIs(report["checkpoint_seed"], False)
        self.assertIs(report["tuned_git"], False)
        self.assertIs(report["no_git_reflogs"], False)
        if arm == "git":
            logs = self.root / "repo/.git/logs/refs/heads"
            self.assertEqual(len(list(logs.glob("candidate-*"))), 2)
        else:
            self.assertIsInstance(report["live_wal_bytes"], int)
        self.assertEqual(report["mode"], "100755")
        self.assertEqual(report["arm"], arm)
        self.assertEqual(report["label"], "diagnostic")
        self.assertIs(report["isolated_volume_required"], True)
        self.assertEqual(report["count"], 2)
        self.assertEqual(report["verified"], 2)
        self.assertEqual(report["trees"], expected)
        self.assertEqual(report["free_bytes"], {"base": 10000, "initialized": 8100, "retained": 8123})
        self.assertEqual(report["candidate_bytes"], -23)  # preserve noise without clipping
        self.assertEqual(report["total_bytes"], 1877)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.git("write-tree"), expected[-1])
        self.assertEqual(self.script.read_bytes(), b"local change\n")

    def test_git_candidates(self):
        self.check_arm("git")

    def vepo_binary(self):
        named = os.environ.get("VEPO_BIN")
        choices = [Path(named)] if named else [HERE.parent / "target" / mode / "vepo"
                                                for mode in ("release", "debug")]
        binary = next((p for p in choices if p.is_file()), None)
        if binary is None:
            if named or os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1":
                self.fail("missing vepo binary")
            self.skipTest("set VEPO_BIN or build vepo")
        return str(binary.resolve())

    def test_vepo_candidates(self):
        self.check_arm("vepo", self.vepo_binary())

    def cli_report(self, arm, sample, *extra):
        args = ["bench_candidate_storage.py", "--root", str(self.root), "--arm", arm,
                "--repo", str(self.repo), "--base", self.base, "--path", self.path,
                "--count", "2", *extra]
        with patch.object(sys, "argv", args), patch.object(sys, "stdout", io.StringIO()) as out, \
                patch.object(storage, "sample", sample):
            storage.main()
        return json.loads(out.getvalue())

    def test_checkpoint_reports_both_live_and_checkpointed_storage(self):
        sizes = []

        def sample(root):
            wal = root / "repo/.vepo/vepo.db-wal"
            sizes.append(wal.stat().st_size if wal.exists() else 0)
            return (10000, 8100, 7100, 8200)[len(sizes) - 1]

        result = self.cli_report("vepo", sample, "--vepo", self.vepo_binary(), "--checkpoint-vepo")
        self.assertIs(result["checkpoint_vepo"], True)
        self.assertEqual(result["verified"], 2)
        self.assertEqual(len(sizes), 4)
        self.assertEqual(result["live_wal_bytes"], sizes[2])
        self.assertEqual(sizes[3], 0)
        self.assertEqual(result["checkpoint_result"], [0, 0, 0])
        self.assertEqual(result["free_bytes"], {
            "base": 10000, "initialized": 8100, "retained": 7100, "checkpointed": 8200,
        })
        self.assertEqual(result["candidate_bytes"], 1000)
        self.assertEqual(result["total_bytes"], 2900)
        self.assertEqual(result["checkpointed_candidate_bytes"], -100)
        self.assertEqual(result["checkpointed_total_bytes"], 1800)

    def test_checkpoint_seed_compares_matching_wal_states(self):
        sizes = []

        def sample(root):
            wal = root / "repo/.vepo/vepo.db-wal"
            sizes.append(wal.stat().st_size if wal.exists() else 0)
            return (10000, 8100, 9100, 7100, 8200)[len(sizes) - 1]

        report = self.cli_report("vepo", sample, "--vepo", self.vepo_binary(), "--checkpoint-seed")
        self.assertIs(report["checkpoint_seed"], True)
        self.assertIs(report["checkpoint_vepo"], True)
        self.assertEqual(report["verified"], 2)
        self.assertEqual(report["free_bytes"], {
            "base": 10000, "initialized": 8100, "checkpointed_seed": 9100,
            "retained": 7100, "checkpointed": 8200,
        })
        self.assertEqual(report["checkpointed_seed_result"], [0, 0, 0])
        self.assertEqual(report["checkpoint_result"], [0, 0, 0])
        self.assertEqual((sizes[2], sizes[4]), (0, 0))
        self.assertEqual(report["live_wal_bytes"], sizes[3])
        self.assertEqual(report["candidate_bytes"], 1000)
        self.assertEqual(report["checkpointed_candidate_bytes"], 900)
        self.assertEqual(report["checkpointed_total_bytes"], 1800)

    def test_tuned_git_keeps_base_pack_and_omits_optional_metadata(self):
        packs = []

        def sample(root):
            git_dir = root / "repo/.git"
            self.assertFalse((git_dir / "info/refs").exists())
            self.assertEqual(list((git_dir / "logs/refs/heads").glob("candidate-*")), [])
            objects = git_dir / "objects/pack"
            self.assertEqual(list(objects.glob("*.bitmap")), [])
            packs.append(set(objects.glob("*.pack")))
            return 10000

        with patch.object(subprocess, "run", wraps=subprocess.run) as run:
            report = self.cli_report("git", sample, "--tuned-git")
        repacks = [call.args[0] for call in run.call_args_list if "repack" in call.args[0]]
        self.assertEqual(len(repacks), 2)
        for args in repacks:
            self.assertTrue({"-n", "-f", "--threads=1", "--no-write-bitmap-index"} <= set(args), args)
        self.assertTrue(packs[0])
        self.assertEqual(packs[0], packs[1])
        self.assertLess(packs[1], packs[2])
        self.assertIs(report["tuned_git"], True)
        self.assertIs(report["pack_git"], True)
        self.assertIs(report["no_git_reflogs"], True)
        self.assertEqual(report["packed_candidate_refs"], 2)
        self.assertEqual(report["verified"], 2)

    def test_packed_git_without_candidate_reflogs(self):
        logs = self.root / "repo/.git/logs/refs/heads"

        def sample(root):
            self.assertEqual(list(logs.glob("candidate-*")), [])
            return 10000

        result = self.cli_report("git", sample, "--no-git-reflogs", "--pack-git")
        self.assertIs(result["no_git_reflogs"], True)
        self.assertEqual(result["packed_candidate_refs"], 2)
        self.assertEqual(result["verified"], 2)
        self.assertEqual(list(logs.glob("candidate-*")), [])

    def test_git_packed_candidates(self):
        packed_at_sample = []
        packs = []

        def sample(root):
            git_dir = root / "repo/.git"
            packed_at_sample.append((git_dir / "packed-refs").read_text().count(" refs/heads/candidate-"))
            packs.append(set((git_dir / "objects/pack").glob("*.pack")))
            return 10000

        with patch.object(storage, "sample", sample):
            report = storage.run(self.root, "git", self.repo, self.base, self.path, 2, pack_git=True)
        self.assertEqual(packed_at_sample, [0, 0, 2])
        self.assertTrue(packs[0])
        self.assertEqual(packs[0], packs[1])
        self.assertLess(packs[1], packs[2])  # New pack without replacing the base pack.
        self.assertEqual(report["packed_candidate_refs"], 2)
        self.assertIs(report["pack_git"], True)
        self.assertIsNone(report["candidate_types"])
        work = self.root / "repo"
        refs = (work / ".git/packed-refs").read_text().splitlines()
        for i in (1, 2):
            branch = f"refs/heads/candidate-{i}"
            self.assertIn(f"{self.git('-C', str(work), 'rev-parse', branch)} {branch}", refs)
            self.assertFalse((work / ".git" / branch).exists())
        objects = self.git("-C", str(work), "count-objects", "-v").splitlines()
        self.assertIn("count: 0", objects)
        self.assertNotIn("in-pack: 0", objects)

    def check_rust(self, arm, binary="vepo"):
        original = (self.repo / "tiny.rs").read_bytes()
        for edit, expected_type in (
            ("replace", ("Structural", "replace_decl")),
            ("slash-comment", ("Anchored", "replace_anchor")),
            ("hash-comment", ("Blob", "put_blob")),
        ):
            with self.subTest(edit=edit):
                root = self.root / edit
                root.mkdir()
                options = {"needle": "0", "replacement": "{n} + {n}"} if edit == "replace" else {}
                with patch.object(storage, "sample", return_value=10000):
                    report = storage.run(root, arm, self.repo, self.base, "tiny.rs", 2,
                                         vepo=binary, edit=edit, **options)
                self.assertEqual(report["edit"], edit)
                self.assertEqual(report["needle"], options.get("needle"))
                self.assertEqual(report["replacement"], options.get("replacement"))
                self.assertIs(report["pack_git"], False)
                self.assertEqual(report["packed_candidate_refs"], 0)
                self.assertEqual(report["verified"], 2)
                self.assertEqual(len(report["trees"]), 2)
                for i, tree in enumerate(report["trees"], start=1):
                    if edit == "replace":
                        expected = original.replace(b"0", f"{i} + {i}".encode())
                    else:
                        prefix = "//" if edit == "slash-comment" else "#"
                        expected = original + f"\n{prefix} candidate {i}\n".encode()
                    actual = subprocess.check_output(["git", "show", f"{tree}:tiny.rs"],
                                                     cwd=root / "repo", env=self.env)
                    self.assertEqual(actual, expected)
                if arm == "git":
                    self.assertIsNone(report["candidate_types"])
                else:
                    tier, kind = expected_type
                    self.assertEqual(report["candidate_types"], [[{"tier": tier, "kind": kind}]] * 2)

    def test_git_edit_shapes(self):
        self.check_rust("git")

    def test_rust_edit_shapes_and_operation_types(self):
        # A hash comment is invalid Rust and forces whole-file fallback.
        self.check_rust("vepo", self.vepo_binary())

    def test_invalid_edits_and_control_options(self):
        failures = [
            {"edit": "unknown"},
            {"edit": "slash-comment", "needle": "aaa"},
            {"edit": "hash-comment", "replacement": "{n}"},
            {"edit": "replace", "needle": "aaa"},
            {"edit": "replace", "replacement": "{n}"},
            {"edit": "replace", "needle": "", "replacement": "{n}"},
            {"edit": "replace", "needle": "aaa", "replacement": "constant"},
            {"edit": "replace", "needle": "missing", "replacement": "{n}"},
            {"edit": "replace", "needle": "aa", "replacement": "{n}"},  # overlaps
            {"edit": "replace", "needle": "2", "replacement": "{n}"},  # second is a no-op
            {"arm": "vepo", "tuned_git": True},
            {"arm": "git", "checkpoint_seed": True},
            {"arm": "vepo", "pack_git": True},
            {"arm": "vepo", "no_git_reflogs": True},
            {"arm": "git", "checkpoint_vepo": True},
        ]
        for i, options in enumerate(failures):
            root = self.root / str(i)
            root.mkdir()
            args = dict(root=root, arm="git", repo=self.repo, base=self.base, path="repeated", count=2)
            args.update(options)
            with self.subTest(options=options), patch.object(storage, "sample") as sample:
                with self.assertRaises(ValueError):
                    storage.run(**args)
                sample.assert_not_called()
                self.assertEqual(list(root.iterdir()), [])

    def test_occupied_measurement_root_is_untouched(self):
        sentinel = self.root / "existing"
        sentinel.write_bytes(b"keep me")
        with patch.object(storage, "sample") as sample, self.assertRaises(ValueError):
            storage.run(self.root, "git", self.repo, self.base, self.path, 1)
        sample.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [sentinel])
        self.assertEqual(sentinel.read_bytes(), b"keep me")

    def test_invalid_requests_never_start_measurement(self):
        for field, value in (("count", 0), ("count", -1), ("base", "HEAD"),
                             ("arm", "unknown"), ("path", "../src/run.sh")):
            args = dict(root=self.root, arm="git", repo=self.repo, base=self.base,
                        path=self.path, count=1)
            args[field] = value
            with self.subTest(field=field, value=value), patch.object(storage, "sample") as sample:
                with self.assertRaises(ValueError):
                    storage.run(**args)
                sample.assert_not_called()
                self.assertEqual(list(self.root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
