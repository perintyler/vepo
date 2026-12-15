#!/usr/bin/env python3
"""Tests for bench_guard.py. Run: python3 scripts/test_bench_guard.py"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_guard  # noqa: E402

# A stand-in harness. Its file name is not one of bench_guard.HARNESSES, so the pgrep check
# for pre-lock runs ignores it.
HARNESS = textwrap.dedent(
    """
    import json, sys, time
    sys.path.insert(0, {here!r})
    import bench_guard

    def main():
        print("started", flush=True)
        time.sleep(float(sys.argv[1]))
        print(json.dumps(bench_guard.record()), flush=True)
        return 0

    raise SystemExit(bench_guard.main("fake", main))
    """
)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="bench-guard-test-")
        self.dir = Path(self.tmp.name)
        self.script = self.dir / "fake_harness.py"
        self.script.write_text(HARNESS.format(here=str(HERE)))
        # Look for pre-lock runs only inside this test's directory, so a real benchmark running
        # on the machine doesn't stall the tests.
        self.pgrep = f"[Pp]ython[^ ]* .*{self.dir}/git_workflow_bench\\.py"
        os.environ["VEPO_BENCH_PGREP"] = self.pgrep
        self.env = dict(os.environ, VEPO_BENCH_DIR=str(self.dir / "bench"), VEPO_BENCH_NOISY_LOAD="1000")
        self.env.pop("VEPO_BENCH_LOCK", None)
        self.env.pop("VEPO_BENCH_LOCK_OWNER", None)

    def tearDown(self):
        os.environ.pop("VEPO_BENCH_PGREP", None)
        self.tmp.cleanup()

    def spawn(self, seconds: float, **env) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, str(self.script), str(seconds)], env={**self.env, **env},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def test_second_run_waits_for_the_first(self):
        a = self.spawn(1.5)
        self.assertEqual(a.stdout.readline().strip(), "started")
        t0 = time.monotonic()
        b = self.spawn(0)
        out_b, err_b = b.communicate(timeout=30)
        waited = time.monotonic() - t0
        a.communicate(timeout=30)
        self.assertEqual((a.returncode, b.returncode), (0, 0))
        self.assertGreater(waited, 1.0)
        self.assertIn("waiting: fake (pid", err_b)
        rec = json.loads(out_b.splitlines()[1])
        self.assertGreater(rec["lock"]["waited_s"], 0.5)

    def test_refuse_mode_exits_75_without_running(self):
        a = self.spawn(1.5)
        self.assertEqual(a.stdout.readline().strip(), "started")
        b = self.spawn(0, VEPO_BENCH_LOCK="refuse")
        out_b, err_b = b.communicate(timeout=30)
        a.communicate(timeout=30)
        self.assertEqual(b.returncode, bench_guard.EXIT_LOCKED)
        self.assertNotIn("started", out_b)
        self.assertIn("not starting fake", err_b)

    def test_timeout_gives_up(self):
        a = self.spawn(4)
        self.assertEqual(a.stdout.readline().strip(), "started")
        b = self.spawn(0, VEPO_BENCH_LOCK_TIMEOUT="0.5")
        b.communicate(timeout=30)
        a.kill()
        a.communicate()
        self.assertEqual(b.returncode, bench_guard.EXIT_LOCKED)

    def test_lock_is_released_when_the_holder_is_killed(self):
        a = self.spawn(60)
        self.assertEqual(a.stdout.readline().strip(), "started")
        a.kill()
        a.communicate()
        b = self.spawn(0, VEPO_BENCH_LOCK="refuse")
        b.communicate(timeout=30)
        self.assertEqual(b.returncode, 0)

    def test_child_harness_shares_its_parents_lock(self):
        parent = self.dir / "parent_harness.py"
        parent.write_text(textwrap.dedent(
            f"""
            import subprocess, sys
            sys.path.insert(0, {str(HERE)!r})
            import bench_guard

            def main():
                return subprocess.run([sys.executable, {str(self.script)!r}, "0"]).returncode

            raise SystemExit(bench_guard.main("parent", main))
            """
        ))
        p = subprocess.run([sys.executable, str(parent)], env={**self.env, "VEPO_BENCH_LOCK": "refuse"},
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        rec = json.loads(p.stdout.splitlines()[1])
        self.assertTrue(rec["lock"]["inherited"])

    def test_a_stale_owner_variable_does_not_skip_the_lock(self):
        a = self.spawn(1.5)
        self.assertEqual(a.stdout.readline().strip(), "started")
        b = self.spawn(0, VEPO_BENCH_LOCK="refuse", VEPO_BENCH_LOCK_OWNER=str(a.pid))
        b.communicate(timeout=30)
        a.communicate(timeout=30)
        self.assertEqual(b.returncode, bench_guard.EXIT_LOCKED)

    def test_waits_for_a_run_that_predates_the_lock(self):
        # A process named like a real harness that never takes the lock.
        old = self.dir / "git_workflow_bench.py"
        old.write_text("import time\nprint('started', flush=True)\ntime.sleep(1.5)\n")
        a = subprocess.Popen([sys.executable, str(old)], stdout=subprocess.PIPE, text=True)
        self.assertEqual(a.stdout.readline().strip(), "started")
        seen = [args for _, args in bench_guard._processes() if "git_workflow_bench" in args]
        self.assertTrue(any(str(a.pid) == line.split()[0] for line in bench_guard.other_harnesses()),
                        f"pattern {self.pgrep!r} found nothing among {seen!r}")
        refused = self.spawn(0, VEPO_BENCH_LOCK="refuse")
        _, err = refused.communicate(timeout=30)
        self.assertEqual(refused.returncode, bench_guard.EXIT_LOCKED)
        self.assertIn("predates the lock", err)
        b = self.spawn(0)
        b.communicate(timeout=30)
        self.assertEqual(b.returncode, 0)
        self.assertIsNotNone(a.poll())  # b started only after the old run ended
        a.communicate()

    def test_a_shell_that_mentions_a_harness_is_not_a_run(self):
        a = subprocess.Popen(["sh", "-c", f"sleep 3; : python3 {self.dir}/git_workflow_bench.py"])
        try:
            self.assertFalse(any(str(a.pid) == line.split()[0] for line in bench_guard.other_harnesses()))
        finally:
            a.kill()
            a.wait()

    def test_record_and_run_log(self):
        a = self.spawn(0)
        out, _ = a.communicate(timeout=30)
        rec = json.loads(out.splitlines()[1])
        for side in ("start", "end"):
            self.assertEqual(len(rec[side]["loadavg"]), 3)
            self.assertIn("swap_used_mb", rec[side])
            self.assertTrue(all(v is not None for v in rec[side]["disk_free_gb"].values()))
        self.assertFalse(rec["noisy"])
        log = [json.loads(line) for line in (self.dir / "bench" / "runs.jsonl").read_text().splitlines()]
        self.assertEqual([(r["harness"], r["exit"]) for r in log], [("fake", 0)])

    def test_noisy_run_is_flagged(self):
        a = self.spawn(0, VEPO_BENCH_NOISY_LOAD="-1000")
        out, err = a.communicate(timeout=30)
        rec = json.loads(out.splitlines()[1])
        self.assertTrue(rec["noisy"])
        self.assertIn("NOISY", err)


class JudgeTest(unittest.TestCase):
    def test_thresholds(self):
        snap = lambda load: {"loadavg": [load, 0, 0]}  # noqa: E731
        self.assertEqual(bench_guard.judge(snap(5.0), snap(6.0), 10, 1, 0.5), [])
        self.assertEqual(len(bench_guard.judge(snap(5.1), snap(6.0), 10, 1, 0.5)), 1)
        self.assertEqual(len(bench_guard.judge(snap(1.0), snap(6.1), 10, 1, 0.5)), 1)
        # An 8-agent harness may add 8 to the load by itself.
        self.assertEqual(bench_guard.judge(snap(1.0), snap(12.9), 10, 8, 0.5), [])

    def test_refuse_noisy(self):
        noisy = {"load": {"noisy": True, "noisy_reasons": ["load 9.00 at start"]}}
        self.assertIn("load 9.00", bench_guard.refuse_noisy(noisy, "vue"))
        self.assertIsNone(bench_guard.refuse_noisy(noisy, "vue", allow=True))
        self.assertIsNone(bench_guard.refuse_noisy({"load": {"noisy": False}}, "vue"))
        self.assertIsNone(bench_guard.refuse_noisy({}, "vue"))  # results that predate the record


class RenderTest(unittest.TestCase):
    def test_render_bench_refuses_noisy_results(self):
        with tempfile.TemporaryDirectory() as td:
            res = Path(td) / "results.json"
            row = {"repo": "vue", "scenario": "land", "n": 3, "failures": [], "median_ms": 1.0, "p25_ms": 1.0, "p75_ms": 1.0}
            meta = {
                "fixtures": {"vue": {"url": "u", "head": "0" * 40, "tracked_files": 1}},
                "machine": {"platform": "p", "machine": "m"}, "iterations": 3, "warmup": 1, "tools": {},
                "load": {"noisy": True, "noisy_reasons": ["load 9.00 at start is above 5.0"]},
            }
            res.write_text(json.dumps({"meta": meta, "results": [
                dict(row, tool="git (single checkout)"), dict(row, tool="vepo land")]}))
            full = Path(td) / "full.md"
            cmd = [sys.executable, str(HERE / "render_bench.py"), str(res), "--full", str(full)]
            p = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(p.returncode, 2)
            self.assertIn("refusing vue: noisy run", p.stderr)
            self.assertFalse(full.exists())
            p = subprocess.run(cmd + ["--draft"], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("Noisy run: not for docs", full.read_text())
            meta["load"]["noisy"] = False
            res.write_text(json.dumps({"meta": meta, "results": []}))
            self.assertEqual(subprocess.run(cmd, capture_output=True, text=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
