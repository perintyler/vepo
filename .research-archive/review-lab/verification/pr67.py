"""Independent behavioral specification for PR 67. Imported by a disposable worker."""

import json
import os
import subprocess
from pathlib import Path


def run(binary, baseline, report):
    repo = Path("fixture").resolve()
    (repo / "src").mkdir(parents=True)
    env = dict(
        os.environ,
        VEPO_DATA_DIR=str(repo.parent / "store"),
        VEPO_SKELETON_DIR=str(repo.parent / "pool"),
    )
    for var in ("CARGO_TARGET_DIR", "CARGO_BUILD_BUILD_DIR"):
        env.pop(var, None)

    def invoke(*argv, codes=(0,)):
        p = subprocess.run(
            argv, env=env, cwd=repo, text=True, capture_output=True, timeout=50
        )
        if p.returncode not in codes:
            raise RuntimeError((argv, p.returncode, p.stderr[-500:]))
        return p.stdout.strip()

    lib = repo / "src/lib.rs"
    (repo / "Cargo.toml").write_text(
        '[package]\nname="fixture"\nversion="0.1.0"\nedition="2021"\n'
    )
    lib.write_text(
        '#[test] fn fixture_check(){ std::fs::read_to_string("fixture.txt").unwrap(); }\n'
    )
    (repo / "fixture.txt").write_text("tracked")
    invoke("git", "init", "-q")
    invoke("git", "add", ".")
    base = invoke(
        "git",
        "-c",
        "user.name=fixture",
        "-c",
        "user.email=fixture@invalid",
        "commit-tree",
        invoke("git", "write-tree"),
        "-m",
        "control",
    )
    invoke("git", "update-ref", "HEAD", base)
    invoke(binary, "init")
    invoke(binary, "new", "deleted")
    invoke(
        binary, "run", "--backend", "mac-skeleton", "deleted", "--", "rm", "fixture.txt"
    )
    invoke(binary, "new", "passing")
    replacement = repo.parent / "passing.rs"
    replacement.write_text(
        '#[test] fn fixture_check(){ let err=std::fs::read_to_string("missing").unwrap_err(); assert_eq!(err.kind(),std::io::ErrorKind::NotFound); eprintln!("{err}"); }\n'
    )
    invoke(
        binary, "edit", "passing", "src/lib.rs", "--file", str(replacement.resolve())
    )
    for case, delta, show, expected in [
        ("quiet", "passing", False, "passed"),
        ("diagnostic", "passing", True, "passed"),
        ("deleted", "deleted", True, "failed"),
    ]:
        pin = json.loads(invoke(binary, "read", delta, "src/lib.rs", "--json"))[
            "delta_id"
        ]
        args = ["cargo", "test", "--offline", "--lib"]
        if show:
            args += ["--", "--show-output"]
        if baseline:
            # Review is new. Compare against the previous standard verifier.
            argv = [binary, "verify", "--json", pin, "--", *args]
            v = json.loads(invoke(*argv, codes=(0, 6, 101)))
            if (
                v["pinned_base_oid"] != base
                or v["pinned_delta_ids"] != [pin]
                or v["runner_mutated_inputs"]
            ):
                raise ValueError("baseline drift")
            status = v["verdict"]
            log = invoke(binary, "logs", v["log_id"])
            tests = (
                ["fixture_check"]
                if "test fixture_check ... "
                + ("FAILED" if expected == "failed" else "ok")
                in log
                else []
            )
            if v["tests_executed"] != 1:
                raise ValueError(v)
            code = v["exit_code"]
            replay = None
            ok = status == expected
            if not ok:
                raise ValueError(v)
        else:
            argv = [
                binary,
                "review",
                pin,
                "--base",
                base,
                "--json",
                "--expect-test",
                "fixture_check",
                "--replay-clean",
                "--",
                *args,
            ]
            v = json.loads(invoke(*argv))
            import hashlib

            if (
                v["tool_identity"]["executable_sha256"]
                != hashlib.sha256(binary.read_bytes()).hexdigest()
            ):
                raise ValueError("tool mismatch")
            rows = v["rows"]
            if (
                v["head_id"] != pin
                or v["base_oid"] != base
                or rows[0]["status"] != "passed"
                or rows[1]["head_id"] != pin
                or any(r["runner_mutated_inputs"] for r in rows)
            ):
                raise ValueError("control failed or drifted")
            head = rows[1]
            status = head["status"]
            tests = head["actual_tests"][expected]
            code = head["exit_code"]
            replay = [r["status"] for r in rows if r["role"] == "clean_replay"]
            ok = (
                status == expected
                and replay == [expected]
                and v["approval_eligible"] == (expected == "passed")
            )
        if tests != ["fixture_check"] or code != (101 if expected == "failed" else 0):
            raise RuntimeError(("fixture did not run as intended", case, tests, code))
        report(
            case,
            ok,
            dict(
                command=list(map(str, argv)),
                pin=pin,
                base=base,
                actual=status,
                expected=expected,
                tests=tests,
                exit=code,
                replay=replay,
                approval_eligible=None if baseline else v["approval_eligible"],
                executable_sha256=v["tool_identity"]["executable_sha256"]
                if not baseline
                else None,
            ),
        )
