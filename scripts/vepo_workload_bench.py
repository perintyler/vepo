#!/usr/bin/env python3
"""Replay disjoint edits to Vepo benchmark tools on a pinned local Git commit.

Compare direct Vepo queue admission with aggregate-first Git using either one
checkout or a worker pool for isolation. Each arm starts with a fresh copy.
Wall and CPU milliseconds include authoring, checks, integration, rerunning
the check and independently auditing the final source tree and checkout.
Fixture import and the initial copy are excluded. Git checks are trusted to
leave the checkout intact. This diagnostic measures no model work and does
not attest to a pre-publication gate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import tempfile
import time

import agent_workload_bench as b
import bench_guard
import vepo_workload_cases as cases
import vepo_workload_git as git_control


def clean_env(home):
    tmp = home / "tmp"
    tmp.mkdir(exist_ok=True)
    env = {k: v for k, v in b.clean_env(home).items()
           if k.startswith(("VEPO_", "GIT_")) or k in ("PATH", "HOME")}
    env.update(TMPDIR=str(tmp), XDG_CONFIG_HOME=str(home / "config"),
               XDG_CACHE_HOME=str(home / "cache"), LC_ALL="C", PYTHONDONTWRITEBYTECODE="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file",
               GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    return env


def clock():
    return time.perf_counter(), b.cpu_seconds()


def elapsed(start, end):
    return [round((z - a) * 1000, 2) for a, z in zip(start, end)]


def bench_vepo(binary, base_repo, tasks, slots, check, failures, score):
    with tempfile.TemporaryDirectory(prefix="vepo-direct-") as td:
        root = Path(td)
        home, repo = root / "home", root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo, symlinks=True)
        base = b.run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
        start = clock()
        b.run([str(binary), "init"], repo, env)
        pins = b.create_direct_variants(binary, repo, env, base, tasks)
        prep = elapsed(start, clock())
        queue = b.queue_then_land(binary, list(pins), check, repo, env,
                                  jobs=slots, include_new=True, expected_pins=pins,
                                  expected_solo_exits=failures)
        if queue.rc or not queue.landed_oid:
            raise RuntimeError(f"Vepo {queue.stage} failed: {queue.stderr[-1200:]}")
        if (queue.report["pinned_head"] != base or queue.report["input_delta_ids"] != pins
                or queue.accepted_delta_ids != [pins[name] for name in queue.accepted]):
            raise RuntimeError("queue inputs differ from the authored candidates")
        result = score("vepo", root, repo, env, base, tasks, slots, queue.accepted,
                       queue.report["solo_failed"], queue.report["incompatible"], start)
        if result["head"] != queue.landed_oid:
            raise RuntimeError("checkout differs from the Vepo landing receipt")
        return dict(result, candidate_deltas=pins, prep_ms=prep,
                    queue_ms=queue.queue_ms, land_ms=queue.land_ms)


def run(repo, vepo, slots=4, all_pass=False):
    if type(slots) is not int or slots < 1:
        raise ValueError("slots must be a positive integer")
    binary = Path(vepo).resolve(strict=True)
    fingerprint = hashlib.sha256(binary.read_bytes()).hexdigest()
    source = Path(repo).resolve(strict=True)
    base = cases.BASE
    check = cases.CHECK
    trees = set()
    runs = []
    with tempfile.TemporaryDirectory(prefix="vepo-replay-", suffix=".noindex") as td:
        root = Path(td).resolve()
        bench_guard.watch_disk(root.parent)
        home, fixture = root / "home", root / "repo"
        home.mkdir()
        fixture.mkdir()
        env = clean_env(home)
        b.run(["git", "init", "-q", "-b", "main"], fixture, env)
        b.run(["git", "fetch", "-q", "--no-tags", "--depth=1", source.as_uri(), base], fixture, env)
        b.run(["git", "reset", "-q", "--hard", base], fixture, env)
        tasks = cases.tasks(fixture, env)
        if all_pass:
            tasks = [t for t in tasks if not t.get("should_fail")]
        names = [t["id"] for t in tasks]
        expected = [t["id"] for t in tasks if not t.get("should_fail")]
        failures = {t["id"]: 23 for t in tasks if t.get("should_fail")}
        if (not expected or len(failures) != (0 if all_pass else 2)
                or len(set(names)) != len(tasks) or len({t["file"] for t in tasks}) != len(tasks)):
            raise ValueError("expected distinct proposals and the requested negative controls")
        b.run(check, fixture, env)

        def score(backend, directory, work, work_env, oid, edits, workers,
                  accepted, rejected, conflicts, start):
            if (oid != base or edits != tasks or workers != slots or accepted != expected
                    or sorted(rejected) != sorted(failures) or conflicts):
                raise RuntimeError(f"unexpected {backend} results: {accepted}, {rejected}, {conflicts}")
            b.run(check, work, work_env)
            audit = clock()
            head = b.verify_result(work, base, edits, accepted, work_env)
            tree = b.run(["git", "rev-parse", head + "^{tree}"], work, work_env).stdout.strip()
            end = clock()
            trees.add(tree)
            if len(trees) != 1:
                raise RuntimeError("different committed trees across runs")
            return dict(backend=backend, base=base, head=head, tree=tree, accepted=accepted,
                        rejected=rejected, publication_verified=False,
                        audit_ms=elapsed(audit, end), total_ms=elapsed(start, end))

        for arm in ("vepo", "single", "pooled", "pooled", "single", "vepo"):
            if arm == "vepo":
                row = bench_vepo(binary, fixture, tasks, slots, check, failures, score)
                pins, width = row["candidate_deltas"], 64
            else:
                row = git_control.bench(fixture, tasks, slots, check, 23, single=arm == "single",
                                        score=score, clean_env=clean_env)
                pins, width = row["candidate_commits"], len(base)
            if (set(pins) != set(names) or len(set(pins.values())) != len(names)
                    or any(not re.fullmatch(f"[0-9a-f]{{{width}}}", key) for key in pins.values())):
                raise RuntimeError(f"missing or invalid candidate pins for {arm}")
            runs.append(dict(row, arm=arm))

        version = b.run([str(binary), "--version"], fixture, env).stdout.strip()
        git = b.run(["git", "--version"], fixture, env).stdout.strip()
        if hashlib.sha256(binary.read_bytes()).hexdigest() != fingerprint:
            raise RuntimeError("Vepo executable changed during the replay")
        return {
            "label": "diagnostic", "publication_verified": False, "slots": slots,
            "base": base, "tree": trees.pop(), "all_pass": all_pass, "tasks": tasks,
            "check": check, "units": ["wall_ms", "cpu_ms"], "runs": runs,
            "vepo_version": version, "vepo_sha256": fingerprint, "git_version": git,
            "python": platform.python_version(), "platform": platform.platform(),
            "load": bench_guard.record(),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."), help="local Git source containing the base")
    parser.add_argument("--vepo", help="path to the Vepo binary")
    parser.add_argument("--slots", type=int, default=4, help="maximum queue or pool workers")
    parser.add_argument("--all-pass", action="store_true", help="omit both negative controls")
    args = parser.parse_args()
    if args.slots < 1:
        parser.error("--slots must be positive")

    def measure():
        result = run(args.repo, b.resolve_vepo_bin(args.vepo), args.slots, args.all_pass)
        print(json.dumps(result, indent=2))

    return bench_guard.main("vepo_workload_bench", measure, own_load=args.slots)


if __name__ == "__main__":
    raise SystemExit(main())
