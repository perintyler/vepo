#!/usr/bin/env python3
"""Run Vepo review on a tiny offline Rust project. Keep the private repo and reports."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    if not __debug__:
        raise SystemExit("Run without Python optimization to verify the demo assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True, help="path to the candidate binary")
    args = parser.parse_args()
    vepo = args.vepo.resolve(strict=True)
    root = Path(tempfile.mkdtemp(prefix="vepo-review-")).resolve()
    print(f"Evidence and private repository in {root}", flush=True)
    repo = root / "repo"
    (repo / "src").mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VEPO_", "GIT_", "CARGO_"))}
    env.update(VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "slots"),
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")

    def run(*cmd, source=None):
        return subprocess.check_output(cmd, cwd=repo, env=env, text=True, input=source, timeout=240).strip()

    lib = "src/lib.rs"
    base_source = "fn add(a:i32,b:i32)->i32 { a+b }\n#[test] fn only_b() { assert_eq!(add(2,3),5); }\n"
    (repo / lib).write_text(base_source)
    (repo / "Cargo.toml").write_text('[package]\nname="demo"\nversion="0.1.0"\nedition="2021"\n')
    run("git", "init", "-q")
    run("git", "add", ".")
    run("git", "-c", "user.name=demo", "-c", "user.email=demo@example.org", "commit", "-qm", "base")
    base = run("git", "rev-parse", "HEAD")
    run(vepo, "init")

    def edit(name, source):
        run(vepo, "edit", name, lib, "--stdin", source=source)
        return json.loads(run(vepo, "read", name, lib, "--json"))["delta_id"]

    fixed = base_source.replace("only_b", "only_a")
    run(vepo, "new", "broken")
    broken = edit("broken", fixed.replace("a+b", "a-b"))
    run(vepo, "fork", "broken", "repair")
    repair = edit("repair", fixed)
    run(vepo, "fork", "broken", "alternative")
    alternative = edit("alternative", fixed.replace("a+b", "a*b"))

    def review(label, head, command, *options):
        output = run(vepo, "review", head, "--base", base, "--expect-test", "only_a",
                     *options, "--out", root / label, "--json", "--", *command)
        report = json.loads(output)
        assert report["base_oid"] == base and report["head_id"] == head
        rows = report["rows"]
        print(label, report["reviewer_decision"], [(r["role"], r["status"]) for r in rows], flush=True)
        assert report["approval_eligible"] is (head == repair)
        return next(r for r in rows if r["role"] == "head_candidate"), report

    # Deliberately run the actual base test executable on the broken revision.
    stale = root / "base-tests"
    run("rustc", "--test", lib, "-o", stale)
    row, _ = review("wrong-binary", broken, [stale])
    assert row["oracle_sha256"] == hashlib.sha256(stale.read_bytes()).hexdigest()
    assert row["exit_code"] == 0 and row["actual_tests"]["passed"] == ["only_b"]
    assert row["status"] == "false_pass_detected"

    cargo = ["cargo", "test", "--offline", "--lib"]
    row, report = review("regression", broken, cargo, "--repair", alternative,
                         "--repair", repair, "--replay-clean")
    assert row["exit_code"] == 101 and "only_a" in row["actual_tests"]["failed"]
    assert any(r["role"] == "base_control" and r["status"] == "passed" for r in report["rows"])
    assert {r["repair_id"]: r["verified_on_clean_replay"] for r in report["repairs"]} == {
        alternative: False, repair: True,
    }
    assert any(f["smallest_verified_repair"]["repair_id"] == repair
               and f["smallest_verified_repair"]["verified_on_clean_replay"] for f in report["findings"])

    row, _ = review("inconclusive", broken, [root / "missing-tool"])
    assert row["status"] == "missing_tool"

    row, report = review("clean", repair, cargo, "--replay-clean")
    assert row["status"] == "passed"
    assert any(r["role"] == "clean_replay" and "only_a" in r["actual_tests"]["passed"]
               for r in report["rows"])


if __name__ == "__main__":
    main()
