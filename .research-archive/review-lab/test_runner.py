import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import agents
import runner
import snapshot


class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "example").write_text("value\n")

    def test_unsupported_repair_and_missing_evidence(self):
        judge = dict(role="judge", finding=dict(repair=""))
        result = dict(
            verdict="confirmed",
            key="x",
            command="probe",
            base_result="ok",
            head_result="failed",
            repair_verified=True,
            repair_result="ok",
        )
        with self.assertRaises(ValueError):
            agents.check(result, judge, self.root)
        result.update(repair_verified=False, command="")
        with self.assertRaises(ValueError):
            agents.check(result, judge, self.root)

    def test_replay_dedup_and_missing_result(self):
        r = self.root
        runner.write(
            r / "manifest.json", dict(workers=["A1", "B1", "C1"], pins={}, mode="test")
        )
        log = runner.Journal(r)
        claim = dict(
            path="example",
            line=1,
            claim="incorrect value",
            reproduction="read value",
            repair="patch",
        )
        with contextlib.redirect_stdout(io.StringIO()):
            log("round_started")
            for arm in "ABC":
                result = dict(
                    hypotheses=["x"],
                    experiments=[],
                    findings=[claim, claim] if arm == "A" else [],
                )
                log(
                    "worker_finished",
                    worker=arm + "1",
                    elapsed=2,
                    status="ok",
                    result=result,
                )
            for i in range(2):
                self.assertFalse(runner.analyze(r))
                report = (json.loads((r / "summary.json").read_text()))["arms"]["A"]
                self.assertEqual(report["unjudged"], 2 - i)
                decision = dict(
                    verdict="confirmed",
                    key="same",
                    command="read",
                    base_result="ok",
                    head_result="failed",
                    repair_verified=True,
                    repair_result="ok",
                )
                log(
                    "worker_finished",
                    worker="judge-A1-" + str(i),
                    status="ok",
                    result=decision,
                )
            log("round_finished")
            self.assertTrue(runner.analyze(r))
            first = (r / "summary.json").read_bytes()
            self.assertTrue(runner.analyze(r))
            self.assertEqual((r / "summary.json").read_bytes(), first)
            stats = json.loads(first)["arms"]["A"]
            self.assertEqual(
                (
                    stats["confirmed_claims"],
                    stats["unique_confirmed"],
                    stats["judge_reported_repairs"],
                ),
                (2, 1, 1),
            )
            log("worker_finished", worker="A1", status="error")
            with self.assertRaises(ValueError):
                runner.analyze(r)

    def test_timeout_and_invalid_json(self):
        e = snapshot.env(self.root / "home")
        for source, exc in [
            ("import time;time.sleep(5)", subprocess.TimeoutExpired),
            ('print("no result")', ValueError),
        ]:
            with self.assertRaises(exc):
                agents.execute(
                    dict(role="reviewer", arm="A", seconds=0.5),
                    self.root,
                    e,
                    dict(mode="external", command=[sys.executable, "-c", source]),
                    None,
                )

    def test_shallow_private_inputs(self):
        source = self.root / "source"
        source.mkdir()
        subprocess.run(["git", "init", "-q", str(source)], check=True)
        subprocess.run(
            ["git", "-C", str(source), "config", "user.email", "test@example.invalid"],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(source), "config", "user.name", "Test"], check=True
        )
        (source / "example").write_text("base\n")
        subprocess.run(["git", "-C", str(source), "add", "example"], check=True)
        subprocess.run(["git", "-C", str(source), "commit", "-qm", "base"], check=True)
        base = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
        ).strip()
        (source / "example").write_text("head\n")
        subprocess.run(["git", "-C", str(source), "commit", "-qam", "head"], check=True)
        head = subprocess.check_output(
            ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
        ).strip()
        binary = self.root / "fake-vepo"
        binary.write_text("#!/bin/sh\nexit 0\n")
        binary.chmod(0o700)
        pins = snapshot.prepare(
            source,
            base,
            head,
            self.root / "seed",
        )
        repo, e, _ = snapshot.workspace(
            self.root / "seed", self.root / "a", pins, binary, "A"
        )
        self.assertEqual(
            set(
                snapshot.cmd(repo, e, "git", "rev-list", "--all").decode().splitlines()
            ),
            {pins["base"], pins["head"]},
        )
        self.assertEqual(snapshot.cmd(repo, e, "git", "remote"), b"")
        with self.assertRaises(RuntimeError):
            snapshot.cmd(repo, e, "git", "cat-file", "-t", "cbf4767")
        with self.assertRaises(RuntimeError):
            snapshot.cmd(repo, e, "vepo", "--version")

    def test_workspace_resolves_delta_without_regular_files(self):
        for case in ("empty", "symlink-only"):
            with self.subTest(case=case):
                source = self.root / case
                source.mkdir()
                subprocess.run(["git", "init", "-q", str(source)], check=True)
                subprocess.run(
                    [
                        "git",
                        "-C",
                        str(source),
                        "config",
                        "user.email",
                        "test@example.invalid",
                    ],
                    check=True,
                )
                subprocess.run(
                    ["git", "-C", str(source), "config", "user.name", "Test"],
                    check=True,
                )
                (source / "example").write_text("base\n")
                subprocess.run(["git", "-C", str(source), "add", "example"], check=True)
                subprocess.run(
                    ["git", "-C", str(source), "commit", "-qm", "base"], check=True
                )
                base = subprocess.check_output(
                    ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
                ).strip()
                (source / "example").unlink()
                if case == "symlink-only":
                    (source / "link").symlink_to("missing-target")
                    subprocess.run(
                        ["git", "-C", str(source), "add", "link"], check=True
                    )
                subprocess.run(["git", "-C", str(source), "add", "-u"], check=True)
                subprocess.run(
                    ["git", "-C", str(source), "commit", "-qm", case], check=True
                )
                head = subprocess.check_output(
                    ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
                ).strip()
                binary = self.root / ("fake-vepo-" + case)
                binary.write_text(f"""#!{sys.executable}
import json, subprocess, sys
args = sys.argv[1:]
if args[:2] == ["status", "--json"]:
    print(json.dumps({{"deltas": [{{"name": "candidate", "id": "candidate-id"}}]}}))
elif args[0] == "run" and "--no-capture" in args:
    command = args[args.index("--") + 1:]
    raise SystemExit(subprocess.call(command))
""")
                binary.chmod(0o700)
                seed = self.root / ("seed-" + case)
                pins = snapshot.prepare(source, base, head, seed)
                _, _, delta = snapshot.workspace(
                    seed, self.root / ("workspace-" + case), pins, binary, "C"
                )
                self.assertEqual(delta, "candidate-id")

    def test_fake_codex_adapter(self):
        repo = self.root / "repo"
        repo.mkdir()
        cli = self.root / "fake"
        cli.write_text(f"""#!{sys.executable}
import json,sys
from pathlib import Path
assert 'read-only' in sys.argv and '--ephemeral' in sys.argv
assert 'Static review' in sys.stdin.read()
Path(sys.argv[sys.argv.index('-o')+1]).write_text(json.dumps(dict(hypotheses=[],experiments=[],findings=[])))
print(json.dumps(dict(type='turn.completed', usage=dict(input_tokens=11))))
""")
        cli.chmod(0o700)
        usage = []
        result, _ = agents.execute(
            dict(role="reviewer", arm="A", limit=3, seconds=4),
            repo,
            snapshot.env(self.root / "home"),
            dict(mode="codex", model="example", codex=str(cli)),
            lambda event, **x: usage.append(x),
        )
        self.assertEqual(result["findings"], [])
        self.assertEqual(usage[0]["usage"]["input_tokens"], 11)


if __name__ == "__main__":
    unittest.main()
