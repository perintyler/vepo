#!/usr/bin/env python3
"""Tests for the tiers of git_workflow_bench.py. Run: python3 scripts/test_bench_tiers.py

The end-to-end tests need a vepo binary: $VEPO_BIN if it is set, else target/release/vepo
or target/debug/vepo. Without one they are skipped, unless VEPO_BENCH_REQUIRE_BINARY=1 (set
in CI), which makes a missing binary an error, so the step can't pass without running them.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import git_workflow_bench as gwb  # noqa: E402


REQUIRE_BINARY = os.environ.get("VEPO_BENCH_REQUIRE_BINARY") == "1"


def find_vepo() -> Path | None:
    named = os.environ.get("VEPO_BIN")
    for cand in ([named] if named else [HERE.parent / "target/release/vepo", HERE.parent / "target/debug/vepo"]):
        if Path(cand).is_file():
            return Path(cand)
    return None


class FamilyTest(unittest.TestCase):
    def test_every_tool_label_has_a_family(self):
        labels = {
            "git (single checkout)": "git", "git switch + merge --ff-only": "git", "git merge-tree (no checkout)": "git",
            "git worktree": "worktree", "git worktree (already open)": "worktree",
            "git worktree (sparse: lib/)": "sparse", "Worktrunk": "worktrunk", "clove": "clove",
            "jj": "jj", "jj new A B": "jj", "ripgrep": "ripgrep", "git grep": "git-grep",
            "vepo": "vepo", "vepo slot (cold pool)": "vepo", "vepo grep (warm index)": "vepo",
            "git (tuned)": "git-tuned", "git (tuned, sparse: lib/)": "git-tuned", "jj (watchman)": "jj",
            "vepo slot (git inside)": "vepo",
        }
        for label, fam in labels.items():
            self.assertEqual(gwb.family(label), fam, label)
            self.assertIn(fam, gwb.FAMILIES)


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = gwb.BaselineStore(Path(self.tmp.name), {"system": "test", "cpus": 4, "memory_gb": 4})
        self.key = self.store.key("vue", "abc123", "open 4", {"git": "git version 2.53.0"})
        self.rows = [
            {"tool": "git worktree", "median_ms": 100.0, "repo": "vue", "scenario": "open 4"},
            {"tool": "vepo slot (warm pool)", "median_ms": 10.0, "repo": "vue", "scenario": "open 4"},
            {"tool": "Worktrunk", "repo": "vue", "scenario": "open 4", "failures": ["boom"]},
        ]

    def tearDown(self):
        self.tmp.cleanup()

    def test_nothing_stored(self):
        self.assertEqual(self.store.lookup(self.key, 50.0), (None, "nothing stored for this machine"))

    def test_round_trip_keeps_only_measured_competitors(self):
        self.store.save(self.key, 50.0, self.rows, "proof")
        entry, why = self.store.lookup(self.key, 52.0)
        self.assertEqual(why, "")
        self.assertEqual([r["tool"] for r in entry["rows"]], ["git worktree"])
        self.assertEqual(entry["failed"], ["Worktrunk"])  # a compare run reports it as missing
        row = gwb.stored_rows(entry, {"vepo"})[0]
        self.assertEqual((row["source"], row["stored"]["tier"], row["stored"]["anchor_ms"]), ("stored", "proof", 50.0))
        # A family measured in this run is not also taken from the store.
        self.assertEqual(gwb.stored_rows(entry, {"vepo", "worktree"}), [])

    def test_anchor_drift_over_ten_percent_invalidates(self):
        self.store.save(self.key, 50.0, self.rows, "proof")
        self.assertIsNotNone(self.store.lookup(self.key, 54.9)[0])
        self.assertIsNotNone(self.store.lookup(self.key, 45.1)[0])
        entry, why = self.store.lookup(self.key, 56.0)
        self.assertIsNone(entry)
        self.assertIn("anchor drifted +12%", why)
        self.assertIn("anchor drifted -12%", self.store.lookup(self.key, 44.0)[1])

    def test_each_part_of_the_key_invalidates(self):
        self.store.save(self.key, 50.0, self.rows, "proof")
        for changed, key in {
            "tools": self.store.key("vue", "abc123", "open 4", {"git": "git version 2.54.0"}),
            "fixture_commit": self.store.key("vue", "def456", "open 4", {"git": "git version 2.53.0"}),
            "harness": dict(self.key, harness="other"),
        }.items():
            entry, why = self.store.lookup(key, 50.0)
            self.assertIsNone(entry)
            self.assertIn(changed, why)

    def test_another_machine_or_scenario_sees_nothing(self):
        self.store.save(self.key, 50.0, self.rows, "proof")
        smaller = gwb.BaselineStore(Path(self.tmp.name), {"system": "test", "cpus": 6, "memory_gb": 6})
        self.assertIsNone(smaller.lookup(smaller.key("vue", "abc123", "open 4", {"git": "git version 2.53.0"}), 50.0)[0])
        other = self.store.key("vue", "abc123", "open 1", {"git": "git version 2.53.0"})
        self.assertIsNone(self.store.lookup(other, 50.0)[0])


@unittest.skipUnless(find_vepo() or REQUIRE_BINARY, "no vepo binary (set VEPO_BIN or build one)")
class TierTest(unittest.TestCase):
    """Runs the real harness on a tiny local repository."""

    @classmethod
    def setUpClass(cls):
        if not find_vepo():
            raise RuntimeError("VEPO_BENCH_REQUIRE_BINARY=1 but there is no vepo binary at "
                               f"{os.environ.get('VEPO_BIN') or 'target/release/vepo or target/debug/vepo'}")
        cls.tmp = tempfile.TemporaryDirectory(prefix="gwb-test-")
        cls.dir = Path(cls.tmp.name)
        src = cls.dir / "src"
        src.mkdir()
        (src / "a.py").write_text("def alpha():\n    return 1\n\n\ndef beta():\n    return 2\n")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "uploadpack.allowAnySHA1InWant=true"]
        subprocess.run([*git, "init", "-q", "-b", "main"], cwd=src, check=True)
        subprocess.run([*git, "add", "."], cwd=src, check=True)
        subprocess.run([*git, "commit", "-qm", "init"], cwd=src, check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=src, capture_output=True, text=True, check=True).stdout.strip()
        cls.fixture = gwb.Fixture(
            name="tiny", url=str(src), commit=head,
            edit_a=gwb.Edit("a.py", "    return 1\n", "    return 10\n"),
            edit_b=gwb.Edit("a.py", "    return 2\n", "    return 20\n"),
            literal="alpha", regex=r"def [a-z]+",
        )
        cls.env = mock.patch.dict(os.environ, {"VEPO_BENCH_DIR": str(cls.dir / "bench")})
        cls.env.start()
        cls.fixtures = mock.patch.dict(gwb.FIXTURES, {"tiny": cls.fixture})
        cls.fixtures.start()

    @classmethod
    def tearDownClass(cls):
        cls.fixtures.stop()
        cls.env.stop()
        cls.tmp.cleanup()

    def run_bench(self, name: str, *args: str, drift: float = 1000.0) -> dict:
        out = self.dir / name
        argv = ["git_workflow_bench.py", "--vepo", str(find_vepo()), "--repos", "tiny", "--scenarios", "start-edit,land",
                "--cache", str(self.dir / "fixtures"), "--out", str(out), *args]
        log = io.StringIO()
        with mock.patch.object(sys, "argv", argv), mock.patch.object(gwb, "ANCHOR_DRIFT", drift), contextlib.redirect_stdout(log):
            self.assertEqual(gwb.main(), 0, log.getvalue())
        data = json.loads((out / "results.json").read_text())
        for r in data["results"]:
            self.assertEqual(r["failures"], [], r)
        return data

    def tools(self, data: dict, source: str | None = None) -> set[str]:
        return {gwb.family(r["tool"]) for r in data["results"] if r.get("source") == source}

    def test_1_explore_measures_vepo_once(self):
        data = self.run_bench("explore", "--tier", "explore")
        self.assertEqual(self.tools(data), {"vepo"})
        self.assertEqual({r["n"] for r in data["results"]}, {1})
        self.assertEqual((data["meta"]["tier"], data["meta"]["warmup"]), ("explore", 0))
        self.assertNotIn("baselines", data["meta"])
        self.assertFalse((self.dir / "bench" / "baselines").exists())
        self.assertIn("Explore-tier run: not for docs", (self.dir / "explore" / "results.md").read_text())

    def test_1b_a_real_run_records_the_metrics_and_run_conditions(self):
        data = self.run_bench("metrics", "--tier", "explore", "--tools", "vepo,git")
        meta = data["meta"]
        self.assertNotIn("sampler_error", meta)
        self.assertRegex(meta["binary"]["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(meta["binary"]["version"], meta["tools"]["vepo"])
        if meta["binary"]["revision"] is not None:  # None for a build made outside a Git checkout
            self.assertIn(meta["binary"]["revision"], meta["binary"]["version"])
        self.assertTrue(meta["filesystems"]["work"]["type"])
        for scen in ("tiny/start-edit", "tiny/land"):
            (only_round,) = meta["tool_order"][scen]
            self.assertEqual(sorted(only_round["order"]), sorted(r["tool"] for r in data["results"]
                                                                 if r["scenario"] == {"tiny/start-edit": "start+edit", "tiny/land": "land"}[scen]))
        self.assertEqual({d["control"] for d in meta["noise_floor"].values()}, {"git (single checkout)", "git switch + merge --ff-only"})
        for r in data["results"]:
            for name in ("max_ms", "p95_ms", "cpu_ms", "cpu_waited_ms", "cpu_detached_ms", "peak_rss_mb", "noise_floor_pct"):
                self.assertIn(name, r, r["tool"])
            self.assertGreater(r["cpu_ms"], 0, r["tool"])
            self.assertGreater(r["peak_rss_mb"], 0, r["tool"])
            # Either the tree went quiet and both are known, or it never did and neither is claimed.
            self.assertEqual("quiet_ms" in r, "idle_rss_mb" in r, r["tool"])
            self.assertTrue("quiet_ms" in r or r.get("quiet_timeouts"), r["tool"])

    def test_2_tools_picks_families(self):
        data = self.run_bench("tools", "--tier", "explore", "--tools", "vepo,worktree")
        self.assertEqual(self.tools(data), {"vepo", "worktree"})

    def test_3_compare_reuses_what_a_proof_run_was_asked_to_store(self):
        # Nothing stored yet: compare measures the competitors itself and stores nothing.
        first = self.run_bench("compare1", "--tier", "compare")
        self.assertLessEqual({"vepo", "git", "worktree"}, self.tools(first))
        self.assertEqual(self.tools(first, "stored"), set())
        self.assertEqual(set(first["meta"]["baselines"]["remeasured"]), {"tiny/start-edit", "tiny/land"})
        self.assertEqual(set(first["meta"]["baselines"]["not_saved"]), {"tiny/start-edit", "tiny/land"})
        self.assertEqual({r["n"] for r in first["results"]}, {3})
        self.assertFalse((self.dir / "bench" / "baselines").exists())

        seed = self.run_bench("seed", "--tier", "proof", "--save-baselines")
        self.assertEqual(seed["meta"]["baselines"]["saved"], ["tiny/start-edit", "tiny/land"])
        self.assertEqual({r["n"] for r in seed["results"]}, {7})

        second = self.run_bench("compare2", "--tier", "compare")
        self.assertEqual(self.tools(second), {"vepo"})
        self.assertLessEqual({"git", "worktree"}, self.tools(second, "stored"))
        self.assertEqual(second["meta"]["baselines"]["stored"], ["tiny/start-edit", "tiny/land"])
        stored = {(r["scenario"], r["tool"]): r["median_ms"] for r in second["results"] if r.get("source") == "stored"}
        # The noise control is a second copy of one tool; it is measured in every run, never stored.
        measured = {(r["scenario"], r["tool"]): r["median_ms"] for r in seed["results"]
                    if gwb.family(r["tool"]) != "vepo" and not r.get("noise_control_of")}
        self.assertEqual({r["noise_control_of"] for r in second["results"] if r.get("noise_control_of")}, {"vepo", "vepo land"})
        self.assertEqual(stored, measured)
        self.assertIn("stored 20", (self.dir / "compare2" / "results.md").read_text())

        # An anchor outside the tolerance sends the competitors back to be measured.
        third = self.run_bench("compare3", "--tier", "compare", drift=-1.0)
        self.assertEqual(self.tools(third, "stored"), set())
        self.assertIn("anchor drifted", third["meta"]["baselines"]["remeasured"]["tiny/land"])

    def test_4_proof_measures_everything_and_refuses_tools(self):
        data = self.run_bench("proof", "--tier", "proof", "--iterations", "2")
        self.assertNotIn("baselines", data["meta"])  # a plain proof run measures no anchor and stores nothing
        self.assertLessEqual({"vepo", "git", "worktree"}, self.tools(data))
        self.assertEqual(self.tools(data, "stored"), set())
        with mock.patch.object(sys, "argv", ["x", "--vepo", "v", "--tier", "proof", "--tools", "vepo"]), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exit_:
            gwb.main()
        self.assertEqual(exit_.exception.code, 2)

    def test_5_only_proof_results_render_for_docs(self):
        render = [sys.executable, str(HERE / "render_bench.py")]
        full = self.dir / "full.md"
        p = subprocess.run([*render, str(self.dir / "compare2" / "results.json"), "--full", str(full)], capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("compare-tier run, not proof", p.stderr)
        self.assertFalse(full.exists())
        proof = json.loads((self.dir / "proof" / "results.json").read_text())
        p = subprocess.run([*render, str(self.dir / "proof" / "results.json"), "--full", str(full)], capture_output=True, text=True)
        # A proof row names a clean vepo revision. A binary built from a dirty or unknown tree
        # (a local build) is refused; CI builds from a clean checkout and renders.
        if gwb.unpublishable_binary(proof["meta"]["binary"]):
            self.assertEqual(p.returncode, 2)
            self.assertRegex(p.stderr, "no vepo revision recorded|dirty tree")
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn(f"`{proof['meta']['binary']['revision']}` | proof |", p.stdout)


if __name__ == "__main__":
    unittest.main()
