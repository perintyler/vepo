#!/usr/bin/env python3
"""Measure Vepo status scaling. Synthetic diagnostic, no competitor claims.

Default runs validate full status including every expected warning. --summary
validates only the saved inventory and skipped checks. Its pair count is null.
Use status_matrix.py for interleaved full-output comparisons on shared history.
"""
import argparse
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import statistics
import subprocess
import tempfile
import time


def bench(args, root):
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               GIT_CONFIG_NOSYSTEM="1", VEPO_DATA_DIR=str(root / "data"), LC_ALL="C")
    env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = "2000-01-01T00:00:00Z"
    repo = root / "fixture"
    repo.mkdir()
    vepo = str(args.vepo.resolve(strict=True))

    def run(*command, data=None):
        return subprocess.check_output(command, input=data, env=env, cwd=repo)

    def git(*command):
        return run("git", *command).decode().strip()

    def mcp(calls):
        payload = b"".join((json.dumps({
            "jsonrpc": "2.0", "id": i, "method": "tools/call",
            "params": {"name": tool, "arguments": fields},
        }) + "\n").encode() for i, (tool, fields) in enumerate(calls))
        responses = {}
        for line in run(vepo, "mcp", data=payload).splitlines():
            response = json.loads(line)
            result = response["result"]
            if result.get("isError") or response["id"] in responses:
                raise ValueError(response)
            responses[response["id"]] = json.loads(result["content"][0]["text"])
        if set(responses) != set(range(len(calls))):
            raise ValueError("incomplete MCP response")
        return [responses[i]["delta_id"] for i in range(len(calls))]

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("commit", "--allow-empty", "-qm", "base")
    base = git("rev-parse", "HEAD")
    run(vepo, "init")
    names = ["d%06d" % i for i in range(args.count)]
    # This create spelling is supported on both sides of the MCP catalog change.
    created = mcp([("vepo_delta_create", {"name": name}) for name in names])
    ids = mcp([("vepo_edit", {"delta": name, "expected_delta_id": pin,
                             "path": ("shared" if args.shared else name) + ".txt",
                             "content": name + "\n"}) for name, pin in zip(names, created)])
    expected = dict(zip(names, ids))
    if len(set(ids)) != args.count:
        raise ValueError("fixture did not create distinct candidates")
    if args.behind:
        git("commit", "--allow-empty", "-qm", "advance")
    head = git("rev-parse", "HEAD")
    command = [vepo, "status", "--json"]
    if args.summary:
        command.append("--summary")
    pairs = list(itertools.combinations(names, 2)) if args.shared and not args.summary else []
    id_field = "delta_id" if args.summary else "id"
    result = dict(version=run(vepo, "--version").decode().strip(),
                  binary_sha256=hashlib.sha256(Path(vepo).read_bytes()).hexdigest(),
                  os=platform.platform(), cpus=os.cpu_count(), git=git("--version"),
                  base=base, head=head, count=args.count, shared=args.shared,
                  behind=args.behind, summary=args.summary, samples=[])
    for i in range(args.rounds + 1):
        load = os.getloadavg()
        start = time.perf_counter_ns()
        raw = run(*command)
        ms = (time.perf_counter_ns() - start) / 1e6
        report = json.loads(raw)
        rows = report["deltas"]
        if (report["head"] != head or len(rows) != args.count
                or {r["name"]: r[id_field] for r in rows} != expected
                or not all(r["base_oid"] == base and r["ops"] == 1 and r["conflicts"] == 0
                           for r in rows)):
            raise ValueError("incorrect saved inventory")
        if args.summary:
            skipped = {"ancestry", "landed", "radar", "slots", "unsaved_changes", "mounts"}
            omitted = {"behind_head", "base_relation", "landed", "rebase_recommended",
                       "open_slots", "unsaved_state", "unsaved_changes"}
            if (report["summary"] is not True or set(report["skipped"]) != skipped
                    or report["target_ref"] != "refs/heads/main" or report["target_oid"] != head
                    or {"radar", "active_slots", "unreachable_slots", "mounts"}.intersection(report)
                    or any(omitted.intersection(r) for r in rows)):
                raise ValueError("summary misreported skipped checks or target")
        elif (not all(r["behind_head"] == args.behind and not r["landed"] for r in rows)
              or [tuple(w["deltas"]) for w in report["radar"]] != pairs):
            raise ValueError("incorrect full status analysis")
        if i:
            result["samples"].append(dict(ms=ms, load=load, bytes=len(raw),
                                          pairs=None if args.summary else len(pairs)))
    if hashlib.sha256(Path(vepo).read_bytes()).hexdigest() != result["binary_sha256"]:
        raise ValueError("executable changed during measurement")
    times = sorted(s["ms"] for s in result["samples"])
    result.update(median_ms=statistics.median(times), p95_ms=times[math.ceil(.95 * len(times)) - 1])
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--shared", action="store_true")
    parser.add_argument("--behind", action="store_true")
    parser.add_argument("--summary", action="store_true",
                        help="measure saved inventory only; skip ancestry, radar and Slot queries")
    args = parser.parse_args()
    if min(args.count, args.rounds) < 1 or (args.shared and not args.summary and args.count > 256):
        parser.error("positive counts required, full shared path runs limited to 256 candidates")
    with tempfile.TemporaryDirectory(suffix=".noindex") as temp:
        print(json.dumps(bench(args, Path(temp).resolve()), indent=2))
