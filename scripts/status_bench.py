#!/usr/bin/env python3
"""Measure Vepo status scaling. Synthetic diagnostic, no competitor claims."""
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
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("VEPO_", "GIT_"))}
    env.update(HOME=str(root), GIT_CONFIG_NOSYSTEM="1", VEPO_DATA_DIR=str(root / "data"))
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
    created = mcp([("vepo_delta", {"action": "create", "name": name}) for name in names])
    ids = mcp([("vepo_edit", {"delta": name, "expected_delta_id": pin,
                             "path": ("shared" if args.shared else name) + ".txt",
                             "content": name + "\n"}) for name, pin in zip(names, created)])
    expected = dict(zip(names, ids))
    if len(set(ids)) != args.count:
        raise ValueError("fixture did not create distinct candidates")
    if args.behind:
        git("commit", "--allow-empty", "-qm", "advance")
    head = git("rev-parse", "HEAD")
    pairs = list(itertools.combinations(names, 2)) if args.shared else []
    result = dict(version=run(vepo, "--version").decode().strip(),
                  binary_sha256=hashlib.sha256(Path(vepo).read_bytes()).hexdigest(),
                  os=platform.platform(), cpus=os.cpu_count(), git=git("--version"),
                  base=base, head=head, count=args.count, shared=args.shared,
                  behind=args.behind, samples=[])
    for i in range(args.rounds + 1):
        load = os.getloadavg()
        start = time.perf_counter_ns()
        raw = run(vepo, "status", "--json")
        ms = (time.perf_counter_ns() - start) / 1e6
        report = json.loads(raw)
        rows = report["deltas"]
        if (report["head"] != head or len(rows) != args.count
                or {r["name"]: r["id"] for r in rows} != expected
                or not all(r["base_oid"] == base and r["ops"] == 1
                           and r["behind_head"] == args.behind and not r["landed"] for r in rows)
                or [tuple(w["deltas"]) for w in report["radar"]] != pairs):
            raise ValueError("incorrect status output")
        if i:
            result["samples"].append(dict(ms=ms, load=load, bytes=len(raw), pairs=len(pairs)))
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
    args = parser.parse_args()
    if min(args.count, args.rounds) < 1 or (args.shared and args.count > 256):
        parser.error("positive counts required, shared path runs limited to 256 candidates")
    with tempfile.TemporaryDirectory(suffix=".noindex") as temp:
        print(json.dumps(bench(args, Path(temp)), indent=2))
