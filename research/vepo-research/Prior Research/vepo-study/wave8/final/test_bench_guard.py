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
from decimal import Decimal
from enum import IntEnum
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench_guard  # noqa: E402

# A stand-in harness. Most tests save it under a name that is not one of
# bench_guard.HARNESSES; `RealNameTest` saves it as real harness names inside a stand-in
# checkout, which is what two real benchmarks waiting for each other look like.
HARNESS = textwrap.dedent(
    """
    import json, sys, time
    sys.path.insert(0, {here!r})
    import bench_guard

    def main():
        t0 = time.time()
        print("started", flush=True)
        time.sleep(float(sys.argv[1]))
        print(json.dumps(bench_guard.record()), flush=True)
        print(json.dumps([t0, time.time()]), flush=True)
        return 0

    raise SystemExit(bench_guard.main("fake", main))
    """
)


class GuardCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="bench-guard-test-")
        self.dir = Path(self.tmp.name)
        self.script = self.dir / "fake_harness.py"
        self.script.write_text(HARNESS.format(here=str(HERE)))
        # A stand-in checkout: harness scripts are recognised by `scripts/<name>.py` beside
        # `crates/vepo-cli`.
        self.checkout = self.dir / "checkout"
        (self.checkout / "crates" / "vepo-cli").mkdir(parents=True)
        (self.checkout / "scripts").mkdir()
        # Look for pre-lock runs only inside this test's directory, so a real benchmark running
        # on the machine doesn't stall the tests.
        os.environ["VEPO_BENCH_LEGACY_ROOT"] = str(self.dir)
        os.environ["VEPO_BENCH_DIR"] = str(self.dir / "bench")
        self.env = dict(os.environ, VEPO_BENCH_NOISY_LOAD="1000")
        self.env.pop("VEPO_BENCH_LOCK", None)
        self.env.pop("VEPO_BENCH_LOCK_OWNER", None)

    def tearDown(self):
        os.environ.pop("VEPO_BENCH_LEGACY_ROOT", None)
        os.environ.pop("VEPO_BENCH_DIR", None)
        self.tmp.cleanup()

    def spawn(self, seconds: float, **env) -> subprocess.Popen:
        return subprocess.Popen(
            [sys.executable, str(self.script), str(seconds)], env={**self.env, **env},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )


class GuardTest(GuardCase):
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
        old = self.checkout / "scripts" / "git_workflow_bench.py"
        old.write_text("import time\nprint('started', flush=True)\ntime.sleep(1.5)\n")
        a = subprocess.Popen([sys.executable, str(old)], stdout=subprocess.PIPE, text=True)
        self.assertEqual(a.stdout.readline().strip(), "started")
        seen = [args for _, args in bench_guard._processes() if "git_workflow_bench" in args]
        self.assertTrue(any(str(a.pid) == line.split()[0] for line in bench_guard.other_harnesses()),
                        f"nothing found among {seen!r}")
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
        a = subprocess.Popen(["sh", "-c", f"sleep 3; : python3 {self.checkout}/scripts/git_workflow_bench.py"])
        try:
            self.assertFalse(any(str(a.pid) == line.split()[0] for line in bench_guard.other_harnesses()))
        finally:
            a.kill()
            a.wait()

    def test_record_and_run_log(self):
        a = self.spawn(0)
        out, _ = a.communicate(timeout=30)
        rec = json.loads(out.splitlines()[1])
        self.assertNotIn(str(Path.home()), json.dumps(rec))  # paths are written with ~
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


class RealNameTest(GuardCase):
    """Harnesses under their real file names, in a stand-in checkout."""

    def real(self, name: str, seconds: float, **kw) -> subprocess.Popen:
        script = self.checkout / "scripts" / f"{name}.py"
        script.write_text(HARNESS.format(here=str(HERE)))
        proc = subprocess.Popen([sys.executable, kw.pop("argv0", str(script)), str(seconds)], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kw)
        self.addCleanup(lambda: proc.poll() is None and (proc.kill(), proc.communicate()))
        return proc

    def test_two_waiting_harnesses_both_run_once_the_holder_is_done(self):
        # Each waiter used to take the other for a benchmark that predates the lock, give
        # the lock back and sleep, for ever.
        a = self.real("perf_gate", 2)
        self.assertEqual(a.stdout.readline().strip(), "started")
        b = self.real("compare", 0.3)
        c = self.real("git_workflow_bench", 0.3, cwd=self.checkout, argv0="scripts/git_workflow_bench.py")
        time.sleep(1.0)  # both are waiting now
        self.assertLessEqual({b.pid, c.pid}, bench_guard.participants())
        self.assertEqual(bench_guard.other_harnesses(), [], "a harness waiting for the lock is not a running benchmark")
        t0 = time.monotonic()
        spans = []
        for proc in (a, b, c):
            out, err = proc.communicate(timeout=25)  # a livelock ends here
            self.assertEqual(proc.returncode, 0, err)
            self.assertNotIn("predates the lock", err)
            spans.append(json.loads(out.splitlines()[-1]))
        self.assertLess(time.monotonic() - t0, 15)
        spans.sort()
        for (_, end), (start, _) in zip(spans, spans[1:]):
            self.assertLessEqual(end, start, f"two harnesses ran at once: {spans}")
        self.assertEqual(bench_guard.participants(), set())  # everyone signed off

    def test_only_this_repositorys_scripts_count_as_benchmarks(self):
        sleeper = "import time\nprint('started', flush=True)\ntime.sleep(20)\n"
        elsewhere = self.dir / "elsewhere" / "scripts"  # no crates/vepo-cli beside it
        elsewhere.mkdir(parents=True)
        procs = {}
        for label, path in (("unrelated", elsewhere / "bench.py"), ("loose", self.dir / "compare.py"),
                            ("ours", self.checkout / "scripts" / "bench.py")):
            path.write_text(sleeper)
            procs[label] = subprocess.Popen([sys.executable, str(path)], stdout=subprocess.PIPE, text=True)
        # Started by a relative path from inside the checkout, as people do.
        (self.checkout / "scripts" / "perf_gate.py").write_text(sleeper)
        procs["relative"] = subprocess.Popen([sys.executable, "scripts/perf_gate.py"], cwd=self.checkout,
                                             stdout=subprocess.PIPE, text=True)
        try:
            for proc in procs.values():
                self.assertEqual(proc.stdout.readline().strip(), "started")
            found = {int(line.split()[0]) for line in bench_guard.other_harnesses()}
            self.assertEqual(found, {procs["ours"].pid, procs["relative"].pid})
        finally:
            for proc in procs.values():
                proc.kill()
                proc.communicate()

    def test_command_lines_that_are_not_a_harness_run(self):
        script = self.checkout / "scripts" / "bench.py"
        script.write_text("")
        me = os.getpid()
        self.assertEqual(bench_guard.harness_script(me, f"/usr/bin/python3 {script}"), script.resolve())
        self.assertEqual(bench_guard.harness_script(me, f"/usr/bin/python3 -u {script} --flag"), script.resolve())
        for args in (f"vim {script}", f"/usr/bin/python3 -c pass {script}", f"/usr/bin/python3 -m pytest {script}",
                     f"/usr/bin/python3 {self.checkout}/scripts/test_bench_guard.py",
                     f"/usr/bin/python3 other.py {script}", "/usr/bin/python3"):
            self.assertIsNone(bench_guard.harness_script(me, args), args)

    def test_a_dead_participant_is_forgotten(self):
        done = subprocess.Popen([sys.executable, "-c", "pass"])
        done.wait()
        entry = self.dir / "bench" / "participants" / str(done.pid)
        entry.parent.mkdir(parents=True, exist_ok=True)
        entry.write_text("stale\n")
        self.assertEqual(bench_guard.participants(), set())
        self.assertFalse(entry.exists())

    def test_help_of_a_harness_without_arguments_does_not_run_it(self):
        # bench.py has no argument parser: `-h` used to run the whole suite, outside the lock.
        p = subprocess.run([sys.executable, str(HERE / "bench.py"), "-h"], capture_output=True, text=True, timeout=30,
                           env={**self.env, "VEPO_BIN": str(self.dir / "no-such-binary")})
        self.assertEqual(p.returncode, 0, p.stderr)  # running it would exit 1: the binary does not exist
        self.assertIn("usage: python3 scripts/bench.py", p.stdout)
        self.assertFalse((self.dir / "bench" / "runs.jsonl").exists())

    def test_home_directory_is_written_as_tilde(self):
        self.assertEqual(bench_guard.tilde(Path.home() / ".cache" / "vepo-bench" / "lock"), "~/.cache/vepo-bench/lock")
        self.assertEqual(bench_guard.tilde("/srv/bench"), "/srv/bench")
        self.assertEqual(bench_guard.tilde(str(Path.home()) + "-other/x"), str(Path.home()) + "-other/x")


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
            self.assertIn("Exploratory, not proof", full.read_text())
            meta["load"]["noisy"] = False
            res.write_text(json.dumps({"meta": meta, "results": []}))
            # Quiet, but with no tier and no vepo revision: still not proof.
            self.assertEqual(subprocess.run(cmd, capture_output=True, text=True).returncode, 2)
            meta.update(tier="proof", binary={"revision": "abc1234", "dirty": False})
            res.write_text(json.dumps({"meta": meta, "results": []}))
            self.assertEqual(subprocess.run(cmd, capture_output=True, text=True).returncode, 0)


class BenchGuardTests(unittest.TestCase):
    def test_bad_harness_load_does_not_hide_busy_start(self):
        reasons = bench_guard.judge({"loadavg": [2.25]}, {"loadavg": [0]}, 4, -1, 0.5)
        self.assertEqual(len(reasons), 2)
        self.assertIn("load 2.25 at start is above 2.0 (0.5 x 4 cores)", reasons)

    def test_end_limit_arithmetic_error_is_reported(self):
        low = {"loadavg": [0]}
        # Mixing a float and an integer too large to convert raises OverflowError.
        self.assertEqual(bench_guard.judge(low, None, 1, 10**400, 0.5), [])
        reasons = bench_guard.judge(low, low, 1, 10**400, 0.5)
        self.assertEqual(len(reasons), 1)
        self.assertIn("end", reasons[0])

    def test_overflow_and_missing_load_are_both_reported(self):
        self.assertEqual(len(bench_guard.judge({}, None, 4, 0, 1e308)), 2)

    def test_supplied_snapshots_require_a_valid_first_load(self):
        valid = {"loadavg": [0]}
        invalid = [
            {}, {"loadavg": None}, {"loadavg": []}, {"loadavg": "0"}, {"loadavg": {0: 0}},
            {"loadavg": ["0"]}, {"loadavg": [False]}, {"loadavg": [-1]},
            {"loadavg": [float("nan")]}, {"loadavg": [float("inf")]},
        ]
        self.assertEqual(len(bench_guard.judge(None, None, 4, 1, 0.5)), 1)
        for snapshot in invalid:
            with self.subTest(snapshot=snapshot):
                self.assertIn("at start", bench_guard.judge(snapshot, valid, 4, 1, 0.5)[0])
                self.assertIn("at end", bench_guard.judge(valid, snapshot, 4, 1, 0.5)[0])
        self.assertEqual(len(bench_guard.judge({}, {}, 4, 1, 0.5)), 2)
        self.assertEqual(bench_guard.judge(valid, None, 4, 1, 0.5), [])

    def test_thresholds_and_reasons(self):
        self.assertEqual(bench_guard.judge({"loadavg": (2, None)}, {"loadavg": [3, False]}, 4, 1, 0.5), [])
        self.assertEqual(
            bench_guard.judge({"loadavg": [2.01]}, {"loadavg": [3.01]}, 4, 1, 0.5),
            ["load 2.01 at start is above 2.0 (0.5 x 4 cores)",
             "load 3.01 at end is above 3.0 (0.5 x 4 cores + 1 for the harness itself)"],
        )

    def test_invalid_parameters_and_overflowed_limits(self):
        low = {"loadavg": [0]}
        for args in (
            (False, 1, 0.5), (0, 1, 0.5), (4.0, 1, 0.5),
            (4, float("nan"), 0.5), (4, False, 0.5), (4, -1, 0.5),
            (4, 1, float("inf")), (4, 1, True), (4, 1, -0.5), (4, 1, "0.5"),
        ):
            with self.subTest(args=args):
                self.assertTrue(bench_guard.judge(low, None, *args))
        self.assertIn("at start", bench_guard.judge(low, None, 4, 0, 1e308)[0])
        self.assertIn("at end", bench_guard.judge(low, low, 1, 1e308, 1e308)[0])

    def test_integer_subclasses_are_valid_core_counts(self):
        class Cores(IntEnum):
            FOUR = 4

        self.assertEqual(bench_guard.judge({"loadavg": [1]}, None, Cores.FOUR, 1, 0.5), [])

    def test_decimal_load_and_limit(self):
        above = {"loadavg": [Decimal("3")]}
        self.assertEqual(bench_guard.judge(above, None, 4, 1, Decimal("0.5")),
                         ["load 3.00 at start is above 2.0 (0.5 x 4 cores)"])
        self.assertTrue(bench_guard.judge({"loadavg": [Decimal("NaN")]}, None, 4, 1, 0.5))

    def test_only_compute_requested_limits(self):
        quiet = {"loadavg": [0]}
        self.assertEqual(bench_guard.judge(quiet, None, 1, 1e308, 1e308), [])
        self.assertTrue(bench_guard.judge({"loadavg": [10**401]}, None, 1, 0, 10**400))


if __name__ == "__main__":
    unittest.main()
