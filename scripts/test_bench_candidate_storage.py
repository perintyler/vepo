"""Tiny candidate fixtures. Free-space readings are synthetic, never benchmarks."""

from __future__ import annotations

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

    def test_vepo_candidates(self):
        named = os.environ.get("VEPO_BIN")
        choices = [Path(named)] if named else [HERE.parent / "target" / mode / "vepo"
                                                for mode in ("release", "debug")]
        binary = next((p for p in choices if p.is_file()), None)
        if binary is None:
            if named or os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1":
                self.fail("missing vepo binary")
            self.skipTest("set VEPO_BIN or build vepo")
        self.check_arm("vepo", str(binary.resolve()))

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
