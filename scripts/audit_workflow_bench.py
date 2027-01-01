#!/usr/bin/env python3
"""Audit one complete git_workflow_bench.py results.json against its planned run.

    python3 scripts/audit_workflow_bench.py run/results.json \
        --repos requests --scenarios start-edit,switch,open1

Repeat the original --repos, --scenarios and any --pin arguments. Use the
same harness revision. Supplying the plan independently catches missing
fixtures and entire missing scenarios, even in a partial results.json.
Only exit 0 is eligible for proof reporting. For exploratory reporting,
keep the original results and the reasons for rejection together, label
the run exploratory, and disclose missing tools and failed samples.
The audit checks internal consistency, not the authenticity of measurements
or the correctness of the benchmark's per-iteration verification.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

import bench_guard
import git_workflow_bench as bench


GIT = "git (single checkout)"
WORKTREE = "git worktree (already open)"
SLOT = "vepo slot (already open)"
TUNED = "git (tuned)"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def hex_id(value, length):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{length}}}", value) and int(value, 16)


def cases(fx, scenario, versions, labels):
    """Required result labels and tools, with the noise control first."""
    sparse = [f"git worktree (sparse: {fx.sparse_dir}/)"] if fx.sparse_dir else []
    clove = ["clove"] if versions.get("clove") else []
    fixed = {
        "start-edit": ("start+edit", [GIT, "git worktree", *sparse, *clove, "jj", "vepo"]),
        "switch": ("switch+test", [GIT, WORKTREE, "jj", "vepo run", SLOT]),
        "edit-test": ("edit+test", [GIT, "vepo edit + run", SLOT]),
        "lockfile-switch": ("lockfile switch+test", [GIT + " + pnpm install", WORKTREE, "vepo run", SLOT]),
        "combine": ("combine", ["git merge-tree (no checkout)", "git merge-tree + commit-tree + branch",
                                "git merge (single checkout)", "jj new A B", "vepo compose"]),
        "land": ("land", ["git switch + merge --ff-only", "vepo land"]),
    }
    if scenario in ("switch", "edit-test") and not fx.test:
        return {}
    if scenario == "lockfile-switch" and not fx.drop_dev_dep:
        return {}
    if scenario in fixed:
        return dict([fixed[scenario]])
    if scenario.startswith("open"):
        return {"open " + scenario[4:]: ["git worktree", *sparse, *clove, "Worktrunk",
                                        "vepo slot (cold pool)", "vepo slot (warm pool)",
                                        "vepo new (no directory)"]}
    if scenario == "search":
        return {f"search {kind}": ["git grep", "ripgrep", "vepo grep (cold index)", "vepo grep (warm index)"]
                for kind in ("literal", "regex")}
    if scenario == "everyday-history":
        return {f"history: {op}": [GIT, TUNED, "jj", "vepo"]
                for op in ("log of a directory", "log -1 of a file", "blame of a large file")}

    # The harness can find fewer eligible files than its nominal edit count.
    slot = scenario == "everyday-slot"
    prefix = "in a Slot, git " if slot else ""
    record = scenario == "everyday-record"
    pattern = r"record: ([1-9]\d*) edited files" if record else prefix + r"status: ([1-9]\d*) edited"
    counts = [int(m[1]) for label in labels if (m := re.fullmatch(pattern, label))]
    require(len(counts) == 1 and counts[0] <= (10 if record else 100), f"{scenario}: missing or invalid edits")
    count = counts[0]
    if record:
        return {f"record: {count} edited files": [GIT, TUNED, "jj", "vepo"]}
    tools = [GIT, "git worktree", "vepo slot (git inside)"] if slot else [GIT, TUNED, "jj", "vepo"]
    if not slot and fx.sparse_dir:
        tools.append(f"git (tuned, sparse: {fx.sparse_dir}/)")
    if not slot and versions.get("watchman") and not fx.lean:
        tools.append("jj (watchman)")
    states = ["clean", f"{count} edited"] + ([] if slot else ["cold"])
    return {f"{prefix}{op}: {state}": tools for state in states for op in ("status", "diff")}


def check_meta(meta):
    require(meta["tier"] == "proof" and meta["measured_tools"] == "all" and meta["slot_focus"] is False,
            "requires full proof tier")
    require(meta["harness_version"] == bench.HARNESS_VERSION, "unknown harness version")
    for field in ("iterations", "warmup"):
        require(type(meta[field]) is int and meta[field] >= bench.TIERS["proof"][field], f"invalid {field}")
    build = meta["binary"]
    rev = build["revision"]
    require(isinstance(rev, str) and re.fullmatch("[0-9a-f]{7,40}", rev) and int(rev, 16)
            and build["dirty"] is False and hex_id(build["sha256"], 64)
            and build["version"].endswith(f"({rev}, clean)") and meta["tools"]["vepo"] == build["version"],
            "incomplete or dirty binary identity")
    load = meta["load"]
    require(load["noisy"] is False and load["noisy_reasons"] == [] and load["end"] is not None,
            "noisy or incomplete load record")
    reasons = bench_guard.judge(load["start"], load["end"], load["cpus"], 1, 0.5)
    require(not reasons, "noisy: " + ", ".join(reasons))
    require("uptime_end" in meta and not meta.get("sampler_error"), "unfinished run or sampler error")


def check_row(row, n, control):
    name = f"{row['repo']}/{row['scenario']}/{row['tool']}"
    require(row["failures"] == [] and "stored" not in row and not row.get("quiet_timeouts"),
            f"{name}: failed, stored or timed out")
    require(row.get("noise_control_of") == control, f"{name}: invalid noise control")
    require(type(row["n"]) is int, f"{name}: invalid n")
    if row["scenario"].startswith("history: ") and row["tool"] == "vepo":
        require(row["na"] == bench.NA_HISTORY and row["n"] == 0 and "median_ms" not in row,
                f"{name}: Vepo has no equivalent history operation")
        return
    require(row["n"] == n and "na" not in row, f"{name}: expected n={n}")
    times = [row[k] for k in ("min_ms", "median_ms", "p95_ms", "max_ms")]
    require(all(type(t) in (float, int) and math.isfinite(t) and t > 0 for t in times)
            and times == sorted(times) and (n >= 20 or times[-2] == times[-1]), f"{name}: invalid times")


def audit(data, repos, scenarios, pins):
    meta = data["meta"]
    require("partial" not in data, "partial checkpoint")
    check_meta(meta)
    require(set(meta["fixtures"]) == set(repos) and len(repos) == len(set(repos)), "fixture set mismatch")
    expected = {repo: bench.FIXTURES[repo].commit for repo in repos}
    seen = set()
    for pin in pins:
        repo, _, commit = pin.partition("=")
        require(repo in expected and repo not in seen and hex_id(commit, 40), f"invalid pin: {pin}")
        expected[repo] = commit
        seen.add(repo)
    scenarios = [s for key in scenarios for s in bench.GROUPS.get(key, [key])]
    require(len(set(scenarios)) == len(scenarios) and set(scenarios) <= bench.SCENARIOS.keys(),
            "unknown or duplicate scenario")
    rows = {}
    for row in data["results"]:
        key = row["repo"], row["scenario"], row["tool"]
        require(key not in rows, f"duplicate row: {key}")
        rows[key] = row
    require(rows, "empty results")
    orders = dict(meta["tool_order"])
    iterations, warmup = meta["iterations"], meta["warmup"]
    versions = meta["tools"]
    for repo in repos:
        fx, pin = bench.FIXTURES[repo], meta["fixtures"][repo]
        require(pin["url"] == fx.url and pin["pinned"] is True and hex_id(pin["head"], 40)
                and hex_id(pin["commit"], 40) and pin["commit"] == expected[repo], f"{repo}: invalid fixture pin")
        labels = {label for name, label, _ in rows if name == repo}
        require(labels, f"{repo}: no rows")
        for scenario in scenarios:
            if repo == "linux" and scenario == "open16":
                continue
            path = f"{repo}/{scenario}"
            rounds = orders.pop(path)
            require(len(rounds) == iterations + warmup, f"{path}: incomplete round log")
            tools = Counter()
            for label, lanes in cases(fx, scenario, versions, labels).items():
                if TUNED in lanes:
                    require(meta["tuned_git"]["fsmonitor"] in ("builtin", "watchman"), "missing fsmonitor")
                control = lanes[0]
                for lane in [*lanes, control + bench.NOISE_SUFFIX]:
                    key = repo, label, lane
                    require(key in rows, f"missing row: {key}")
                    row = rows.pop(key)
                    check_row(row, iterations, control if lane.endswith(bench.NOISE_SUFFIX) else None)
                    if "na" not in row:
                        tools[lane] += 1
                    family = bench.family(lane)
                    tool = "git" if family in ("git-grep", "git-tuned", "worktree", "sparse") else family
                    require(isinstance(versions[tool], str) and versions[tool].strip(), f"missing version: {tool}")
            for i, entry in enumerate(rounds):
                require(entry["warmup"] is (i < warmup) and isinstance(entry["order"], list)
                        and Counter(entry["order"]) == tools, f"{path}: missing or extra lane in round {i}")
    require(not orders and not rows, f"unplanned scenarios or rows: {list(orders)} {list(rows)}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results", type=Path)
    parser.add_argument("--repos", required=True)
    parser.add_argument("--scenarios", required=True)
    parser.add_argument("--pin", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        audit(json.loads(args.results.read_text()), args.repos.split(","), args.scenarios.split(","), args.pin)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
        print(f"EXPLORATORY ONLY — proof audit failed: {exc}", file=sys.stderr)
        return 1
    print(f"Proof audit passed for {args.results}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
