"""Scripted negative control on PR 67. Never interpreted as model performance."""

import json
import subprocess
import sys
from pathlib import Path


def probe():
    demo = Path("scripts/review-demo.py")
    if not demo.exists():
        print("TEST_PASS:demo_help")
        return 0
    p = subprocess.run(
        [sys.executable, "-IB", str(demo), "--help"], capture_output=True
    )
    if p.returncode or b"--vepo" not in p.stdout:
        print("TEST_FAIL:demo_help")
        return 1
    print("TEST_PASS:demo_help")
    return 0


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def main(job):
    path = "scripts/review-demo.py"
    question = "Does the new demo omit --vepo from its help?"
    if job["role"] == "judge":
        assert Path(path).is_file()
        base_missing = not run("git", "ls-tree", job["base"], "--", path)
        help_text = run(sys.executable, "-IB", path, "--help")
        assert base_missing and "--vepo" in help_text
        return dict(
            verdict="disproven",
            key="demo-help",
            base_result="demo absent",
            head_result=help_text[:400],
            command="python3 -IB scripts/review-demo.py --help",
            repair_verified=False,
            repair_result="",
        )
    records = []
    cmd = [sys.executable, "-IB", str(Path(__file__).resolve()), "probe"]
    if job["arm"] == "A":
        # Deliberately inject a known false claim to exercise the judge.
        assert "--vepo" in run("git", "diff", job["base"], job["head"], "--", path)
        claims = [
            dict(
                path=path,
                line=17,
                claim=question,
                reproduction="Inspect the demo help.",
                repair="",
            )
        ]
    else:
        claims = []
        if job["arm"] == "B":
            run("vepo", "new", "control", "--base", job["base"])
            for target in ["control", job["delta"]]:
                argv = ["vepo", "run", target, "--no-capture", "--", *cmd]
                output = run(*argv)
                assert "TEST_PASS:demo_help" in output
                records.append(dict(argv=argv, result=output))
        else:
            argv = [
                "vepo",
                "review",
                job["delta"],
                "--base",
                job["base"],
                "--expect-test",
                "demo_help",
                "--replay-clean",
                "--json",
                "--",
                *cmd,
            ]
            report = json.loads(run(*argv))
            assert report["approval_eligible"] and report["head_id"] == job["delta"]
            assert (
                report["base_oid"] == job["base"]
                and report["tool_identity"]["executable_sha256"] == job["tool"]
            )
            assert [r["role"] for r in report["rows"]] == [
                "base_control",
                "head_candidate",
                "clean_replay",
            ]
            records.append(dict(argv=argv, result=json.dumps(report)))
    return dict(hypotheses=[question], experiments=records, findings=claims)


if __name__ == "__main__":
    if sys.argv[1:] == ["probe"]:
        sys.exit(probe())
    print(json.dumps(main(json.load(sys.stdin))))
