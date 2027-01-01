#!/usr/bin/env python3
"""Replay pinned integration policies and cross-check available native binaries."""

import argparse
from collections import Counter
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import select
import shutil
import sqlite3
import subprocess
import sys
import time


GIT_REVISION = "68ced4d352457ef5aaa01f86e7adf314d6c07bf2"
ISOLATION_DELTA = "44efe0a0e9b324689ccc3d93c08eca5cd72f30995d46e459aa718ace38493ad5"
MAIN_GROUPS = (
    ("modern", "legacy"), ("producer", "producer_alias"), ("consumer",),
)
SCENARIOS = {
    "higher_order": MAIN_GROUPS,
    "repaired": MAIN_GROUPS + (("repair",),),
    "unknown": MAIN_GROUPS + (("telemetry",),),
    "divergent_wire": (("modern",), ("legacy",)),
    "missing_role": MAIN_GROUPS + (("not-yet-saved",),),
}
PRIORITY = {"pass": 0, "unknown": 1, "fail": 2}
CLI_STATUS = {"pass": "passed", "unknown": "failed", "fail": "failed", "conflict": "conflict"}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Oracle:
    def __init__(self, path):
        self.evidence = json.loads(path.read_bytes())
        self.bits = self.evidence["mask_bits"]
        self.order = tuple(sorted(self.bits, key=self.bits.__getitem__))
        self.ids = self.evidence["axis_delta_ids"]
        self.target = self.evidence["git_base"]
        self.rows = {row["mask"]: row for row in self.evidence["oracle_rows"]}
        assert set(self.rows) == set(range(1 << len(self.order)))

    def mask(self, names):
        return sum(self.bits[name] for name in names)

    def row(self, names):
        return self.rows[self.mask(names)]

    def witnesses(self, names):
        row = self.row(names)
        return {
            "names": list(names), "mask": row["mask"], "outcome": row["outcome"],
            "verdicts": row["verdicts"], "oracle_candidate_id": row["delta_id"],
        }

    def weight(self, raw):
        base = self.rows[0]["facts"]
        return sum(value != base[field] for field, value in self.rows[raw]["facts"].items())

    def coverage(self, masks):
        rows = [self.rows[raw] for raw in sorted(set(masks))]
        outcomes = Counter(row["outcome"] for row in rows)
        return {
            "masks": [row["mask"] for row in rows],
            "outcomes": dict(outcomes),
            "wire_failures": sum(row["verdicts"].get("wire_compatibility") == "fail" for row in rows),
            "passes": [row["mask"] for row in rows if row["outcome"] == "pass"],
            "distinct_passing_sources": len({
                row["fingerprint"] for row in rows if row["outcome"] == "pass"
            }),
        }

    def check_projection(self):
        tables = {
            name: (item["scope"], {tuple(row["values"]): row["verdict"] for row in item["rows"]})
            for name, item in self.evidence["factor_tables"].items()
        }
        outcomes = Counter()
        for raw in self.rows:
            names = self.rows[raw]["selected"]
            expected = self.rows[raw]
            if {"modern", "legacy"} <= set(names):
                assert expected["outcome"] == "conflict"
                outcomes["conflict"] += 1
                continue
            fields = expected["facts"]
            actual = {
                name: entries[tuple(fields[field] for field in scope)]
                for name, (scope, entries) in tables.items()
            }
            assert expected["verdicts"] == actual, (raw, actual)
            outcome = max(actual.values(), key=PRIORITY.__getitem__)
            assert expected["outcome"] == outcome
            outcomes[outcome] += 1
        assert dict(outcomes) == self.evidence["summary"]["separator"]["mask_outcomes"]


def queue_replay(oracle, names):
    """Pinned Cmd::Queue decision steps with a mask lookup in place of composition/check."""
    cache, lookups, rejected = {}, [], []
    accepted = []

    def check(trial, phase):
        trial = tuple(trial)
        if trial in cache:
            return cache[trial]
        witness = oracle.witnesses(trial)
        lookups.append(witness | {"phase": phase})
        cache[trial] = witness["outcome"] == "pass"
        return cache[trial]

    def bisect(batch, known_fails):
        if not batch:
            return
        trial = accepted + batch
        if not known_fails and check(trial, "bisect"):
            accepted.extend(batch)
            return
        if len(batch) == 1:
            check(trial, "bisect")
            rejected.append(oracle.witnesses(trial) | {"rejected": batch[0]})
            return
        mid = len(batch) // 2
        left, right = batch[:mid], batch[mid:]
        before = len(accepted)
        bisect(left, False)
        bisect(right, len(accepted) == before + len(left))

    solo_failed = []
    if check(list(names), "joint"):
        accepted.extend(names)
    else:
        solo_ok = []
        for name in names:
            (solo_ok if check([name], "solo") else solo_failed).append(name)
        if len(solo_ok) == 1 or (len(solo_ok) > 1 and check(solo_ok, "solo_passers")):
            accepted.extend(solo_ok)
        elif solo_ok:
            accepted.append(solo_ok[0])
            bisect(solo_ok[1:], True)

    result = oracle.witnesses(accepted)
    passing = [raw for raw, row in oracle.rows.items()
               if row["outcome"] == "pass" and set(row["selected"]) <= set(names)]
    maximal_value = max(oracle.weight(raw) for raw in passing)
    strict_supersets = [
        raw for raw in passing if raw & result["mask"] == result["mask"] and raw != result["mask"]
    ]
    return {
        "input": list(names), "accepted": result, "solo_failed": solo_failed, "incompatible": rejected,
        "successful_strict_supersets_of_accepted": strict_supersets,
        "best_available_distinct_fact_count": maximal_value,
        "accepted_distinct_fact_count": oracle.weight(result["mask"]),
        "best_masks": [raw for raw in passing if oracle.weight(raw) == maximal_value],
        "probe_coverage": oracle.coverage(row["mask"] for row in lookups),
        "probe_requests": lookups, "fixture_invocations": sum(row["outcome"] != "conflict" for row in lookups),
    }


def isolation_replay(oracle, primaries, budget, *, baseline_override=None, supersede=False):
    """Scheduler for pinned Investigation::next; no probe can authorize publication."""
    failed = [row for row in primaries if CLI_STATUS[row["outcome"]] == "failed"]
    if not budget:
        return {"budget_per_failed_parent": budget, "worker_order": [], "parents": []}
    reports = []
    for parent in failed:
        baseline = oracle.witnesses([])
        if baseline_override is not None:
            baseline = baseline | {"outcome": baseline_override, "synthetic_baseline": True}
        names = parent["names"]
        omitted = list(names) if len(names) > 1 else []
        probes = []
        status = "complete"
        if baseline["outcome"] != "pass":
            status = "baseline_failed" if baseline["outcome"] == "fail" else "baseline_inconclusive"
        else:
            for name in omitted[:budget - 1]:
                selection = [item for item in names if item != name]
                probes.append(oracle.witnesses(selection) | {"kind": "omit_one", "omitted": name})
            if len(probes) < len(omitted):
                status = "budget_exhausted"
        if supersede and probes:
            reports.append({
                "parent": parent, "status": "superseded",
                "historical_baseline": baseline, "first_omission_discarded": probes[0],
                "current_evidence": [],
            })
            continue
        reports.append({
            "parent": parent, "status": status, "unprobed_omissions": len(omitted) - len(probes),
            "probes": [baseline | {"kind": "target_baseline"}] + probes,
            "publication_eligible": False,
        })
    order = [
        {"parent_mask": row["parent"]["mask"], **row["probes"][index]}
        for index in range(budget)
        for row in reports
        if index < len(row.get("probes", []))
    ]
    return {"budget_per_failed_parent": budget, "worker_order": order, "parents": reports}


def watcher_replay(oracle, groups):
    primaries = [oracle.witnesses(names) for names in product(*groups) if set(names) <= oracle.bits.keys()]
    return {
        "groups": groups,
        "primaries": primaries,
        "coverage": oracle.coverage(row["mask"] for row in primaries),
        "isolation_budget_2": isolation_replay(oracle, primaries, 2),
        "isolation_budget_8": isolation_replay(oracle, primaries, 8),
    }


class Native:
    """Back up a disposable fixture into a new private directory before any writes."""

    def __init__(self, binary, fixture, output, oracle, *, repin=False):
        self.binary = binary
        self.output = output
        self.oracle = oracle
        self.repo = output / "fixture"
        output.mkdir()
        ignored = (".vepo",) if repin else ("vepo.db", "vepo.db-wal", "vepo.db-shm", "logs", "gc.lock")
        shutil.copytree(fixture, self.repo, ignore=shutil.ignore_patterns(*ignored))
        if not repin:
            source_path = (fixture / ".vepo" / "vepo.db").as_uri() + "?mode=ro"
            with sqlite3.connect(source_path, uri=True) as source:
                with sqlite3.connect(self.repo / ".vepo" / "vepo.db") as target:
                    source.backup(target)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith(("GIT_", "VEPO_"))}
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1",
            VEPO_SKELETON_DIR=str(output / "slots"), VEPO_DATA_DIR=str(output / "global-store"),
            GIT_AUTHOR_NAME="Comparator Fixture", GIT_COMMITTER_NAME="Comparator Fixture",
            GIT_AUTHOR_EMAIL="comparator@example.invalid", GIT_COMMITTER_EMAIL="comparator@example.invalid",
            GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z",
        )
        self.python = str(Path(sys.executable).resolve())
        assert self.git("rev-parse", "HEAD") == oracle.target
        assert (self.repo / "checks.py").read_bytes() == subprocess.check_output(
            ["git", "-C", str(self.repo), "show", "HEAD:checks.py"], env=self.env
        )
        self.ids = dict(oracle.ids)
        if repin:
            self.run(binary, "init")
            for name in oracle.order:
                change = {
                    field: value for field, value in oracle.row([name])["facts"].items()
                    if value != oracle.row([])["facts"][field]
                }
                (field, value), = change.items()
                self.run(binary, "new", name, "-a", name)
                self.run(
                    binary, "edit", name, f"facts/{field}.txt", "--stdin",
                    "--expected-delta-id", self.head(name), content=f"state={value}\n",
                )
                self.ids[name] = self.head(name)
        else:
            for name, delta_id in oracle.ids.items():
                assert self.head(name) == delta_id, name
        self.target_ref = "refs/heads/comparator-target"
        self.git("update-ref", self.target_ref, oracle.target)

    def head(self, name):
        rows = json.loads(self.run(self.binary, "op", "log", "--ref", name, "-l", "1", "--json").stdout)
        return rows[0]["new_delta_id"]

    def run(self, *argv, statuses=(0,), content=None):
        job = subprocess.run(argv, cwd=self.repo, env=self.env, capture_output=True, text=True,
                             input=content, timeout=40)
        if job.returncode not in statuses:
            raise RuntimeError((argv, job.returncode, job.stdout, job.stderr))
        return job

    def git(self, *argv):
        return self.run("git", *argv).stdout.strip()

    def queue(self, replay):
        revisions = [self.ids[name] for name in replay["input"]]
        result = self.run(self.binary, "queue", "--json", *revisions, "--", self.python, "checks.py", statuses=(0, 1))
        report = json.loads(result.stdout)
        assert report["pinned_head"] == self.oracle.target
        assert not report["publication_eligible"] and report["landed_oid"] is None
        assert report["accepted"] == [self.ids[name] for name in replay["accepted"]["names"]], report
        assert report["solo_failed"] == [self.ids[name] for name in replay["solo_failed"]], report
        assert [[row["delta"], row["with"]] for row in report["incompatible"]] == [
            [self.ids[row["rejected"]], [self.ids[name] for name in row["names"][:-1]]]
            for row in replay["incompatible"]
        ], report
        return report

    def divergent_queue(self):
        tree = self.git("rev-parse", "HEAD^{tree}")
        target = self.git("commit-tree", tree, "-p", self.oracle.target, "-m", "Queue target")
        author_base = self.git("commit-tree", tree, "-p", self.oracle.target, "-m", "Divergent author base")
        name = "divergent-author"
        self.run(self.binary, "new", name, "--base", author_base)
        self.run(self.binary, "edit", name, "facts/producer.txt", "--stdin",
                 "--expected-delta-id", self.head(name), content="state=on\n")
        delta_id = self.head(name)
        head_ref = self.git("symbolic-ref", "HEAD")
        self.git("update-ref", head_ref, target, self.oracle.target)
        try:
            outcome = self.run(self.binary, "queue", "--auto-rebase", "--json", name,
                               "--", self.python, "checks.py", statuses=(1,))
            report = json.loads(outcome.stdout)
            assert report["solo_failed"] == [name] and report["accepted"] == [], report
            assert report["solo_failures"][name]["base_relation"] == "diverged", report
            assert report["pinned_head"] == target and not report["publication_eligible"], report
            assert self.head(name) == delta_id
            return {"delta_id": delta_id, "author_base": author_base, "report": report}
        finally:
            self.git("update-ref", head_ref, self.oracle.target, target)

    def observer(self, name, replay, isolate=None, move=False):
        binary = self.binary if isolate is None else isolate
        plan = self.output / (name + ".plan.json")
        specification = {
            "groups": replay["groups"], "target_ref": self.target_ref, "watch_ms": 100,
            "command": [self.python, "checks.py"],
        }
        if isolate is not None:
            specification["failure_probe_limit"] = 8
        plan.write_text(json.dumps(specification, indent=2) + "\n")
        with subprocess.Popen(
            [binary, "mcp", "--integrate", plan], cwd=self.repo, env=self.env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0
        ) as owner:
            number = 0

            def status():
                nonlocal number
                number += 1
                request = {
                    "jsonrpc": "2.0", "id": number, "method": "tools/call",
                    "params": {"name": "vepo_status", "arguments": {"wait_for_integration": True}},
                }
                owner.stdin.write(json.dumps(request).encode() + b"\n")
                if not select.select([owner.stdout], [], [], 40)[0]:
                    raise TimeoutError(request)
                response = json.loads(owner.stdout.readline())
                assert response["id"] == number and not response["result"].get("isError"), response
                return response["result"]["structuredContent"]["integration"]

            def check(report, target, *, inherited=()):
                assert not report["publication_eligible"], report
                actual = {tuple(row["names"]): row for row in report["candidates"]}
                assert set(actual) == {tuple(row["names"]) for row in replay["primaries"]}, report
                for expected in replay["primaries"]:
                    names = expected["names"]
                    row = actual[tuple(names)]
                    assert row["ids"] == [self.ids[name] for name in names], row
                    outcome = self.oracle.row(names + list(inherited))["outcome"]
                    assert row["target"] == target and row["status"] == CLI_STATUS[outcome], row
                    assert not row["publication_eligible"], row
                    if outcome == "unknown":
                        assert row["exit_code"] == 2 and row["verified"] is False, row
                if isolate is None:
                    return
                for expected in replay["isolation_budget_8"]["parents"]:
                    row = actual[tuple(expected["parent"]["names"])]
                    investigation = row["investigation"]
                    assert investigation["status"] == expected["status"], investigation
                    assert len(investigation["probes"]) == len(expected["probes"]), investigation
                    for probe, witness in zip(investigation["probes"], expected["probes"]):
                        assert probe["target"] == target and probe["profile"] == row["profile"], probe
                        assert probe["kind"] == witness["kind"], probe
                        assert probe["ids"] == [self.ids[name] for name in witness["names"]], probe
                        assert probe["status"] == CLI_STATUS[witness["outcome"]], probe

            def settled(target):
                deadline = time.monotonic() + 40
                names = {tuple(row["names"]) for row in replay["primaries"]}
                while True:
                    report = status()
                    rows = report["candidates"]
                    if ({tuple(row["names"]) for row in rows} == names and
                            all(row["target"] == target and row["status"] != "pending" for row in rows)):
                        return report
                    if time.monotonic() >= deadline:
                        raise TimeoutError(report)
                    time.sleep(0.1)

            try:
                initial = settled(self.oracle.target)
                check(initial, self.oracle.target)
                result = {"initial": initial}
                if move:
                    tree = self.git("rev-parse", "HEAD^{tree}")
                    next_target = self.git("commit-tree", tree, "-p", self.oracle.target, "-m", "Advance comparator target")
                    self.git("update-ref", self.target_ref, next_target, self.oracle.target)
                    advanced = settled(next_target)
                    check(advanced, next_target)
                    old_rows = {tuple(row["names"]): row for row in initial["candidates"]}
                    for row in advanced["candidates"]:
                        previous = old_rows[tuple(row["names"])]
                        assert row["profile"] == previous["profile"], row
                        assert row["delta_id"] != previous["delta_id"], row
                    result["advanced_target"] = advanced
                    sibling = self.git("commit-tree", tree, "-p", self.oracle.target, "-m", "Divergent comparator target")
                    assert self.run("git", "merge-base", "--is-ancestor", next_target, sibling, statuses=(1,)).returncode == 1
                    self.git("update-ref", self.target_ref, sibling, next_target)
                    diverged = settled(sibling)
                    check(diverged, sibling)
                    result["divergent_target_history_same_tree"] = diverged
                    fixed = self.run("git", "hash-object", "-w", "--stdin", content="state=on\n").stdout.strip()
                    entries = self.git("ls-tree", "HEAD:facts").splitlines()
                    entries = [line if not line.endswith("\trepair.txt") else
                               f"100644 blob {fixed}\trepair.txt" for line in entries]
                    facts_tree = self.run("git", "mktree", content="\n".join(entries) + "\n").stdout.strip()
                    entries = self.git("ls-tree", "HEAD").splitlines()
                    entries = [line if not line.endswith("\tfacts") else
                               f"040000 tree {facts_tree}\tfacts" for line in entries]
                    fixed_tree = self.run("git", "mktree", content="\n".join(entries) + "\n").stdout.strip()
                    repaired = self.git("commit-tree", fixed_tree, "-p", sibling, "-m", "Target provides repair")
                    self.git("update-ref", self.target_ref, repaired, sibling)
                    with_repair = settled(repaired)
                    check(with_repair, repaired, inherited=("repair",))
                    result["target_only_repair"] = with_repair
                    self.git("update-ref", self.target_ref, self.oracle.target, repaired)
                return result
            finally:
                owner.stdin.close()
                if owner.wait(timeout=40):
                    raise RuntimeError(f"integration owner exited {owner.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oracle", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="new scratch directory")
    parser.add_argument("--vepo", type=Path, help="68ced4d binary for native queue/watcher comparisons")
    parser.add_argument("--isolation-vepo", type=Path, help="optional exact 44efe0a0 binary")
    args = parser.parse_args()
    oracle_path = args.oracle.resolve()
    output = args.output.resolve()
    output.mkdir()
    oracle = Oracle(oracle_path)
    oracle.check_projection()

    orders = {
        "all_axis_order": oracle.order,
        "all_reverse": tuple(reversed(oracle.order)),
        "adapter_solo_failure_loses_repair": ("modern", "legacy", "adapter"),
        "adapter_joint_fast_path": ("modern", "adapter"),
        "order_sensitive_higher_order_a": ("modern", "producer", "consumer"),
        "order_sensitive_higher_order_b": ("consumer", "producer", "modern"),
        "three_way_repair_joint": ("modern", "producer", "consumer", "repair"),
        "unknown_and_known_failure": ("modern", "producer", "consumer", "telemetry"),
    }
    queues = {name: queue_replay(oracle, order) for name, order in orders.items()}
    watchers = {name: watcher_replay(oracle, groups) for name, groups in SCENARIOS.items()}
    higher = watchers["higher_order"]["primaries"]
    best_passes = oracle.coverage(oracle.rows)
    factor_summary = oracle.evidence["summary"]
    assert queues["order_sensitive_higher_order_a"]["accepted"]["mask"] != queues["order_sensitive_higher_order_b"]["accepted"]["mask"]
    assert queues["adapter_solo_failure_loses_repair"]["successful_strict_supersets_of_accepted"] == [65]
    assert watchers["divergent_wire"]["coverage"]["outcomes"] == {"conflict": 1}
    assert watchers["missing_role"]["coverage"]["masks"] == []
    assert any(row["verdicts"].get("telemetry_feed") == "unknown" for row in watchers["unknown"]["primaries"])
    assert all(row["outcome"] == "pass" for row in watchers["repaired"]["primaries"])

    # Same parent masks with environmental baseline failures are synthetic
    # scheduler tests. No counterfactual outcome is added to the pinned oracle.
    cases = {
        "failed_baseline": isolation_replay(oracle, higher, 8, baseline_override="fail"),
        "inconclusive_baseline": isolation_replay(oracle, higher, 8, baseline_override="unknown"),
        "parent_key_superseded_in_flight": isolation_replay(oracle, higher, 8, supersede=True),
    }
    assert all(row["status"] == "baseline_failed" and len(row["probes"]) == 1 for row in cases["failed_baseline"]["parents"])
    assert all(row["status"] == "baseline_inconclusive" and len(row["probes"]) == 1 for row in cases["inconclusive_baseline"]["parents"])
    assert cases["parent_key_superseded_in_flight"]["worker_order"] == []

    report = {
        "pins": {
            "queue_and_watcher_git": GIT_REVISION, "isolation_delta": ISOLATION_DELTA,
            "oracle_sha256": sha(oracle_path), "git_base": oracle.target,
            "axes": oracle.ids, "mask_bits": oracle.bits,
        },
        "space": {"algorithm_summary": factor_summary, "global_coverage": best_passes},
        "queue_policy_replay": queues,
        "watcher_policy_replay": watchers,
        "synthetic_isolation_scheduler_controls": cases,
    }
    if args.vepo:
        binary = args.vepo.resolve()
        native_queue = Native(binary, oracle_path.parent / "fixture", output / "native-queue", oracle)
        native = Native(binary, oracle_path.parent / "fixture", output / "native-watcher", oracle, repin=True)
        report["pins"]["vepo_bin_sha256"] = sha(binary)
        report["pins"]["native_watcher_axis_ids"] = native.ids
        report["native_queue"] = {name: native_queue.queue(row) for name, row in queues.items()}
        report["native_queue_divergent_author"] = native.divergent_queue()
        report["native_watcher"] = {
            name: native.observer(name, row, move=name == "higher_order") for name, row in watchers.items()
        }
        if args.isolation_vepo:
            isolate = args.isolation_vepo.resolve()
            report["pins"]["isolation_bin_sha256"] = sha(isolate)
            report["native_isolation"] = {
                name: native.observer("isolation-" + name, row, isolate)
                for name, row in watchers.items()
            }
        assert native.git("rev-parse", "HEAD") == oracle.target
        assert not native.git("status", "--porcelain", "--untracked-files=no")
    (output / "comparison.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Verified comparison written to {output / 'comparison.json'}")


if __name__ == "__main__":
    main()
