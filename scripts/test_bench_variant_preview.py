"""Tiny preview fixtures. Verify measured outputs without enforcing machine timings."""

from __future__ import annotations

import json
import os
import statistics
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_variant_preview as preview  # noqa: E402


class PreviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.repo = home / "source"
        self.repo.mkdir()
        self.env = dict(PATH=os.environ["PATH"], HOME=str(home), GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q", "-b", "main")
        self.path = "src/run.sh"
        self.script = self.repo / self.path
        self.script.parent.mkdir()
        self.script.write_bytes(b"#!/bin/sh\nexit 0\n")
        self.script.chmod(0o755)
        self.git("add", ".")
        self.base = self.git("-c", "user.name=test", "-c", "user.email=test@example.invalid",
                             "commit-tree", self.git("write-tree"), "-m", "fixture")
        self.git("update-ref", "HEAD", self.base)
        self.script.write_bytes(b"unsaved local change\n")
        self.args = dict(repo=self.repo, base=self.base, path=self.path,
                         needle="exit 0", replacement="exit {n}", count=5, sample=3, rounds=2)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env, text=True).strip()

    def binary(self):
        named = os.environ.get("VEPO_BIN")
        choices = [Path(named)] if named else [HERE.parent / "target" / mode / "vepo"
                                                for mode in ("release", "debug")]
        binary = next((p for p in choices if p.is_file()), None)
        if binary is None:
            if named or os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1":
                self.fail("missing vepo binary")
            self.skipTest("set VEPO_BIN or build vepo")
        return str(binary.resolve())

    @patch("shutil.which", side_effect=AssertionError("invalid inputs reached executable lookup"))
    def test_invalid_requests(self, _which):
        for override in (
            dict(base="HEAD"), dict(path="../outside"), dict(needle=""),
            dict(replacement="constant"), dict(count=0), dict(count=4097),
            dict(sample=0), dict(sample=6), dict(rounds=0),
        ):
            with self.subTest(**override), self.assertRaises(ValueError):
                preview.run(**{**self.args, **override})

    def test_rotated_trials_against_pinned_executable(self):
        report = preview.run(**self.args, vepo=self.binary())
        self.assertEqual(report["refs"], 1)
        self.assertEqual(len(set(report["names"])), 3)
        trials = report["trials"]
        self.assertEqual([row["arm"] for row in trials],
                         ["individual", "batch", "batch", "individual"])
        for row in trials:
            self.assertEqual(row["calls"], 1 if row["arm"] == "batch" else 3)
            self.assertEqual(row["verified"], 3)
            self.assertGreater(row["stdout_bytes"], 0)
        for key in ("wall", "cpu"):
            values = {}
            for arm in ("individual", "batch"):
                values[arm] = statistics.median(row[key] for row in trials if row["arm"] == arm)
                self.assertEqual(report["medians"][arm][key], values[arm])
            self.assertAlmostEqual(report["seconds_saved"][key], values["individual"] - values["batch"])
        self.assertEqual(self.script.read_bytes(), b"unsaved local change\n")
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertFalse((self.repo / ".vepo").exists())

    def test_bad_batch_cannot_supply_a_timing(self):
        binary = self.binary()
        loads = json.loads
        for field in ("mode", "order", "bytes"):
            changed = []

            def corrupt(*args, **kwargs):
                row = loads(*args, **kwargs)
                if isinstance(row, dict) and "revisions" in row and "blobs" in row:
                    changed.append(True)
                    first = row["revisions"][0]["files"][0]
                    if field == "mode":
                        first["executable"] = False
                    elif field == "order":
                        row["revisions"].reverse()
                    else:
                        row["blobs"][first["digest"]] = "wrong content"
                return row

            with self.subTest(field=field), patch.object(json, "loads", corrupt):
                with self.assertRaisesRegex(RuntimeError, "preview"):
                    preview.run(**self.args, vepo=binary)
                self.assertTrue(changed)


if __name__ == "__main__":
    unittest.main()
