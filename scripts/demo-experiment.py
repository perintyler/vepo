#!/usr/bin/env python3
"""Compare the two proposed planners in a new repo and keep all evidence there."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DRIVER = """
mod plan;
fn main() {
    if let Some(arg) = std::env::args().nth(1) {
        let (n, budget) = arg.split_once(',').unwrap();
        println!("{:?}", plan::plan(n.parse().unwrap(), budget.parse().unwrap()));
    } else {
        let mut masks = plan::plan(3, 8);
        masks.sort_unstable();
        if masks != (0..8).collect::<Vec<_>>() {
            std::process::exit(1);
        }
    }
}
"""
PROBE = """#!/bin/sh
set -eu
dir=$(mktemp -d) || exit 2
trap 'rm -rf "$dir"' EXIT
rustc main.rs -o "$dir/plan" || exit 2
"$dir/plan" "$@"
"""


def main():
    if not __debug__:
        raise SystemExit("Run without Python optimization to verify the demo assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help="new directory outside the checkout")
    parser.add_argument("--vepo", default="vepo")
    args = parser.parse_args()
    vepo = Path(shutil.which(args.vepo) or args.vepo).resolve(strict=True)
    args.repo.mkdir()
    os.chdir(args.repo)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VEPO_", "GIT_"))}

    def run(*cmd):
        return subprocess.check_output(cmd, env=env, text=True).strip()

    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    env.update(GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    Path("plan.rs").write_text("pub(super) fn plan(n: usize, _: usize) -> Vec<u64> { vec![0, (1 << n) - 1] }\n")
    Path("main.rs").write_text(DRIVER)
    Path("probe.sh").write_text(PROBE)
    Path("probe.sh").chmod(0o755)
    run("git", "init", "-q")
    run("git", "add", "plan.rs", "main.rs", "probe.sh")
    run("git", "-c", "user.name=demo", "-c", "user.email=demo@example.org",
        "commit", "--no-gpg-sign", "-qm", "Check that a full budget covers all subsets")
    run(vepo, "init")
    for name, source in [
        ("A", "crates/vepo-cli/src/experiment/plan.rs"),
        ("B", "scripts/fixtures/experiment/planner_b.rs"),
    ]:
        run(vepo, "new", name)
        run(vepo, "edit", name, "plan.rs", "--file", ROOT / source)

    def experiment(label, revisions, inputs):
        cases = Path(label + ".json")
        cases.write_text(json.dumps(inputs) + "\n")
        report = run(vepo, "experiment", *revisions, "--jobs", "2",
                     "--probe", "./probe.sh", "--cases", cases, "--", "./probe.sh")
        Path(label + "-report.json").write_text(report + "\n")
        return json.loads(report)

    # Search a bounded range of budgets, starting with just the endpoints.
    inputs = [{"input": f"3,{budget}"} for budget in range(2, 6)]
    first = experiment("search", ["A", "B"], inputs)
    assert {e["removed"] for e in first["dependencies"]} == {1, 2}
    assert {e["added"] for e in first["repairs"]} == {1, 2}
    witness = min(first["disagreements"], key=lambda row: row["input"])
    assert witness["input"] == "3,4"
    observations = witness["observations"]
    print("Observed", witness["input"], {o["mask"]: o["stdout"] for o in observations})
    # Prefer singleton coverage when there is no room for every ablation.
    case = next(o["regression"] for o in observations if o["mask"] == 1)
    assert case["expected"] == "[0, 7, 1, 2]\n"
    ids = [candidate["id"] for candidate in first["inputs"]]
    replay = experiment("regression", ids, [case])
    outcomes = {row["mask"]: row["outcome"] for row in replay["probes"]}
    print("Regression", dict(zip(ids, [outcomes[1], outcomes[2]])))
    assert outcomes == {1: "pass", 2: "fail"}


if __name__ == "__main__":
    main()
