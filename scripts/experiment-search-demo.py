#!/usr/bin/env python3
"""Benchmark bounded experiment search against ordinary subset planning.

Usage: python3 scripts/experiment-search-demo.py --vepo /path/to/vepo

All Git repositories and Vepo state live in a fresh temporary directory. The
only inherited Vepo setting is VEPO_TRACE_LOG, which remains useful for tracing.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time


CHECK = """from pathlib import Path
import sys
v = {name: int(Path(name).read_text()) for name in "abcde"}
# The fifth change masks the pair. The interaction-only control ignores c,d,e.
pair = v["a"] and v["b"]
failed = pair if "pair" in sys.argv else ((pair and not v["e"]) or v["c"] or v["d"])
raise SystemExit(int(failed))
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vepo", required=True, type=Path, help="new CLI binary")
    args = parser.parse_args()
    binary = args.vepo.resolve()
    if not binary.is_file():
        parser.error(f"not a file: {binary}")

    # Do not inherit another Vepo installation's state/config; retain tracing.
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("VEPO_", "GIT_")) or k == "VEPO_TRACE_LOG"
    }
    env.update(
        GIT_AUTHOR_NAME="fixture",
        GIT_AUTHOR_EMAIL="fixture@invalid",
        GIT_COMMITTER_NAME="fixture",
        GIT_COMMITTER_EMAIL="fixture@invalid",
    )
    with tempfile.TemporaryDirectory(prefix="vepo-search-bench-") as td:
        root = Path(td)
        repo = root / "repo"
        repo.mkdir()
        env.update(
            VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "slots")
        )

        def call(*cmd: str) -> str:
            return subprocess.check_output(cmd, cwd=repo, env=env, text=True).strip()

        call("git", "init", "-q")
        for name in "abcde":
            (repo / name).write_text("0\n")
        (repo / "check.py").write_text(CHECK)
        call("git", "add", ".")
        call("git", "commit", "-qm", "fixture base")
        call(str(binary), "init")
        for name in "abcde":
            call(str(binary), "new", name)
            call(str(binary), "edit", name, name, "--replace", "0", "--with", "1")

        def experiment(
            extra: tuple[str, ...], label: str, case: str = "multi"
        ) -> tuple[dict, float]:
            start = time.monotonic()
            raw = call(
                str(binary),
                "experiment",
                "a",
                "b",
                "c",
                "d",
                "e",
                "--budget",
                "32",
                "--jobs",
                "2",
                *extra,
                "--",
                "python3",
                "-IB",
                "check.py",
                case,
            )
            elapsed = time.monotonic() - start
            report = json.loads(raw)
            (root / f"{label}.json").write_text(json.dumps(report, indent=2))
            return report, elapsed

        searched, searched_s = experiment(
            ("--context", "demo-v1", "--search"), "search"
        )
        ordinary, ordinary_s = experiment(("--context", "demo-v1"), "ordinary")
        resume_path = root / "search.json"
        resumed, resumed_s = experiment(
            ("--search", "--context", "demo-v1", "--resume", str(resume_path)), "resume"
        )

        # An interaction-only control: pair a,b fails, but neither singleton
        # does. This exercises search behavior without independent failures.
        interaction, interaction_s = experiment(
            ("--context", "interaction-v1", "--search"), "interaction", "pair"
        )
        if (
            interaction["diagnosis"]["minimal_failures"] != [3]
            or not interaction["diagnosis"]["complete"]
        ):
            raise AssertionError(interaction["diagnosis"])
        if (
            resumed["diagnosis"] != searched["diagnosis"]
            or resumed["planner"]["executed"] != 0
            or resumed["planner"]["reused"] != len(searched["rows"])
        ):
            raise AssertionError(resumed["planner"])
        outcomes = {r["mask"]: r["check"]["outcome"] for r in ordinary["rows"]}
        if len(outcomes) != 32 or set(outcomes.values()) != {"fail", "pass"}:
            raise AssertionError(outcomes)
        minimal = sorted(
            m
            for m, result in outcomes.items()
            if result == "fail"
            and all(v == "pass" for k, v in outcomes.items() if k != m and k & m == k)
        )
        if minimal != searched["diagnosis"]["minimal_failures"]:
            raise AssertionError(minimal)
        call(
            str(binary),
            "compose",
            "a",
            "b",
            "c",
            "d",
            "e",
            "--as",
            "bad",
            "--fail-on-conflict",
        )
        call(str(binary), "new", "good")
        call(str(binary), "edit", "good", "a", "--replace", "0", "--with", "2")
        race, _ = experiment(
            (
                "--search",
                "--context",
                "demo-v1",
                "--resume",
                str(resume_path),
                "--repair",
                "bad",
                "--repair",
                "good",
            ),
            "race",
        )
        alternatives = race["race"]["rows"]
        if [r["verified"] for r in alternatives] != [False, True] or race["race"][
            "recommended_id"
        ] != alternatives[1]["id"]:
            raise AssertionError(race["race"])

        def summary(report: dict, seconds: float) -> dict:
            planner = report.get("planner", {})
            return {
                "seconds": round(seconds, 6),
                "executed": planner.get("executed"),
                "reused": planner.get("reused"),
                "diagnosis": report.get("diagnosis"),
                "untested_subsets": report.get("untested_subsets"),
            }

        output = {
            "binary": str(binary),
            "synthetic": {"expected_minimal_failures": [3, 4, 8]},
            "search": summary(searched, searched_s),
            "ordinary": summary(ordinary, ordinary_s),
            "repair_outcomes": [r["verified"] for r in alternatives],
            "resume": summary(resumed, resumed_s),
            "interaction_only": summary(interaction, interaction_s),
        }
        diagnosis = searched.get("diagnosis", {})
        minimal = diagnosis.get("minimal_failures")
        if minimal != [3, 4, 8] or diagnosis.get("complete") is not True:
            raise AssertionError(f"unexpected search diagnosis: {diagnosis}")
        print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
