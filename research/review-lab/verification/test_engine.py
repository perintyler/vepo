import subprocess, tempfile, unittest, copy
from pathlib import Path
from policy import valid_pr67, reduce_rows, suite_status, request, key
from benchmark import controls, frozen
from verify import batch, replay
from analyze import analyze
from transport import execute
from worker import fingerprint

HERE = Path(__file__).resolve().parent


class Engine(unittest.TestCase):
    def test_archived(self):
        data = controls(HERE / "fixtures")
        self.assertEqual(data["historical_41061bc"]["counts"]["false_pass"], 8)
        self.assertEqual(len(frozen()), 16)

    def test_suite(self):
        text = "test needed ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored;"
        self.assertEqual(suite_status(text, 0, ["needed"]), "passed")
        for bad in [
            "",
            text * 2,
            text.replace("needed", "wrong"),
            text.replace("ok", "ignored"),
            text.replace("1 passed", "0 passed"),
        ]:
            self.assertEqual(suite_status(bad, 0, ["needed"]), "false_pass")
        self.assertEqual(suite_status(text, 124, ["needed"]), "inconclusive")

    def test_fanout(self):
        events = []
        rows = batch(
            [{"attempt": 0}, {"attempt": 0}, {"attempt": 1}],
            lambda ident, req: ident,
            lambda *a, **kw: events.append(a[0]),
        )
        self.assertEqual(len(set(rows)), 2)
        self.assertEqual(events, ["queued", "coalesced", "queued"])

    def test_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source"
            src.mkdir()
            script = root / "probe.py"

            def call(body, timeout=5):
                script.write_text("def run(*args):\n    " + body)
                return execute(
                    src,
                    script,
                    dict(
                        id="test", source=fingerprint(src), timeout=timeout, base=False
                    ),
                    None,
                )

            self.assertIn("FileNotFoundError", call("open('missing-tool')")["error"])
            row = call("open('src/change','w').close()")
            self.assertNotEqual(row["source_after"], row["source"])
            with self.assertRaises(subprocess.TimeoutExpired):
                call("import time; time.sleep(2)", 0.3)

    def test_matrix_and_tampering(self):
        plan = dict(
            package="sample",
            bin="app",
            image="image",
            oracle="oracle",
            worker="worker",
            repetitions=2,
            expected=["probe"],
            required={"base": ["t"], "head": ["t"]},
            sources={r: {"digest": r} for r in ["base", "head", "narrow"]},
        )
        rows = []
        output = "test t ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored;"
        for role in plan["sources"]:
            for attempt in (0, 1):
                exe = "/work/cold/test" if attempt else "/work/build/test"
                flags = [
                    "--offline",
                    "--locked",
                    "--message-format=json",
                    "-p",
                    "sample",
                    "--bin",
                    "app",
                ]
                argv = [
                    ["cargo", "--version"],
                    ["rustc", "--version"],
                    ["cargo", "build", *flags],
                    ["cargo", "test", *flags, "--no-run"],
                    [exe, "--list", "--format", "terse"],
                    [exe, "--test-threads=2", "--color=never"],
                ]
                ident = key(request(plan, role, attempt))
                rows.append(
                    dict(
                        role=role,
                        attempt=attempt,
                        id=ident,
                        source=role,
                        source_after=role,
                        uid=1000,
                        oracle="oracle",
                        worker="worker",
                        nonce=ident,
                        image="image",
                        cold=bool(attempt),
                        binary="app",
                        test_sha="test",
                        inventory=["t"],
                        commands=[dict(argv=a, exit=0, stdout=output) for a in argv],
                        suite=dict(output=output, exit=0, sha_after="test"),
                        probes=[
                            dict(
                                name="probe",
                                ok=role != "head",
                                evidence=dict(
                                    actual="failed" if role == "head" else "passed",
                                    expected="passed",
                                    tests=["t"],
                                    exit=101 if role == "head" else 0,
                                    replay=["failed"] if role == "head" else ["passed"],
                                    approval_eligible=role != "head",
                                ),
                            )
                        ],
                    )
                )
        self.assertEqual(reduce_rows(plan, rows)["accepted"], ["narrow"])
        for field, value in [
            ("error", "timeout"),
            ("source_after", "mutated"),
            ("binary", "wrong"),
            ("worker", "drift"),
            ("uid", 0),
            ("inventory", []),
            ("probes", []),
            ("nonce", None),
            ("image", "other"),
            ("id", "stale"),
            ("cold", False),
            ("suite", {}),
        ]:
            changed = copy.deepcopy(rows)
            row = next(r for r in changed if r["role"] == "narrow" and r["cold"])
            row[field] = value
            self.assertFalse(reduce_rows(plan, changed)["accepted"], field)
        changed = copy.deepcopy(rows)
        next(r for r in changed if r["role"] == "narrow")["probes"][0]["evidence"] = {}
        self.assertFalse(
            reduce_rows(plan, changed)["accepted"], "deleted structured evidence"
        )
        changed = copy.deepcopy(rows)
        next(r for r in changed if r["role"] == "narrow")["commands"][3]["argv"][6] = (
            "wrong"
        )
        self.assertFalse(reduce_rows(plan, changed)["accepted"])
        self.assertFalse(reduce_rows(plan, rows[:-1])["accepted"])
        self.assertFalse(reduce_rows(plan, rows + rows[:1])["accepted"])

    def test_decision_component_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bundle = root / "bundle"
            bundle.mkdir()
            plan = {
                "decision_components": {
                    name: "stale"
                    for name in (
                        "policy.py",
                        "verify.py",
                        "transport.py",
                        "analyze.py",
                        "audit.py",
                    )
                }
            }
            (bundle / "plan.json").write_text(__import__("json").dumps(plan))
            with self.assertRaisesRegex(ValueError, "decision component drift"):
                replay(bundle, root / "run")
            with self.assertRaisesRegex(ValueError, "decision component drift"):
                analyze(bundle, root / "run")

    def test_pr67_evidence(self):
        pin, base = "a" * 64, "b" * 40
        cargo = ["--", "cargo", "test", "--offline", "--lib"]
        evidence = dict(
            pin=pin,
            base=base,
            tests=["fixture_check"],
            exit=0,
            expected="passed",
            actual="passed",
            replay=None,
            approval_eligible=None,
            command=["vepo", "verify", "--json", pin, *cargo],
        )
        probe = dict(name="quiet", ok=True, evidence=evidence)
        self.assertTrue(valid_pr67(probe, "base", "bin"))
        evidence.update(
            executable_sha256="bin",
            approval_eligible=True,
            replay=["passed"],
            command=[
                "vepo",
                "review",
                pin,
                "--base",
                base,
                "--json",
                "--expect-test",
                "fixture_check",
                "--replay-clean",
                *cargo,
            ],
        )
        self.assertTrue(valid_pr67(probe, "head", "bin"))
        for field, bad in [
            ("pin", "d" * 64),
            ("approval_eligible", False),
            ("actual", "failed"),
            ("exit", 101),
            ("expected", "failed"),
            ("replay", []),
            ("tests", ["other"]),
            ("executable_sha256", "other"),
        ]:
            self.assertFalse(
                valid_pr67(
                    dict(probe, evidence={**evidence, field: bad}), "head", "bin"
                ),
                field,
            )
