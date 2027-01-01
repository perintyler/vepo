#!/usr/bin/env python3
"""Interleave full-output Vepo status implementations on one frozen synthetic history.

python3 scripts/status_matrix.py --reference before/vepo --candidate after/vepo

Use --candidate more than once for additional builds. The reference creates all
revisions in a private repository. Check the complete warning matrix, pin census
and byte-for-byte stdout before including any timing. No claims about other VCSes.
Durations use monotonic wall time and wait4 CPU time (including waited-for
children). Peak RSS is the kernel high-water mark, not summed across workers.
Phase timings are null for builds without VEPO_STATUS_TIMINGS support. Run on
an idle host with rounds a multiple of the number of binaries for equal exposure.
Requires macOS or Linux, Git, Python 3.9+, and local trusted Vepo binaries.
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
import sys
import tempfile
import time


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(generation, value, edits):
    return ("fn inherited() -> usize { %d }\n" % generation +
            "".join(f"fn item_{i}() -> usize {{ {value} }}\n" for i in range(edits)))


def fixture(args, run):
    """Branch from nonempty common ancestors, repeat names and mix Git bases."""
    def git(*params):
        return run("git", *params).decode().strip()

    def cli(*params, data=None):
        return run(args.reference, *params, input=data)

    def pin(name, path, content):
        record = json.loads(cli("read", name, path, "--json"))
        if record["content"] != content or len(record["delta_id"]) != 64:
            raise ValueError(f"failed fixture readback for {name}")
        return record["delta_id"]

    def edit(name, current, path, content):
        cli("edit", name, path, "--expected-delta-id", current, "--stdin",
            data=content.encode())
        return pin(name, path, content)

    git("init", "-qb", "main")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    shared = "shared.rs"
    blank = source(0, 0, args.edits)
    peers = [f"peer-{i}.rs" for i in range(args.peers)]
    for path in [shared, *peers]:
        (args.repo / path).write_text(blank)
    git("add", ".")
    git("commit", "-qm", "base")
    cli("init")
    inputs = {}
    expected = {}
    keys = sorted(f"{shared}::decl:item_{i}#body" for i in range(args.edits))
    for b in range(args.bases):
        if b:
            git("commit", "--allow-empty", "-qm", f"advance-{b}")
        head = git("rev-parse", "HEAD")
        root = f"b{b}-root"
        cli("new", root)
        parent = pin(root, shared, blank)
        for generation in range(1, args.depth + 1):
            parent = edit(root, parent, shared, source(generation, 0, args.edits))
        inputs[root] = (parent, head, 1)
        branches = {}
        for i in range(args.fanout + len(peers)):
            name = f"b{b}-d{i:04d}"
            cli("fork", parent, name)
            if i < args.fanout:
                # One branch per value. Every pair differs on all edited symbols.
                path = shared
                content = source(args.depth, i + 1, args.edits)
                branches[name] = i
            else:
                # Only the ancestor's inherited edit overlaps any other branch.
                path = peers[i - args.fanout]
                content = source(0, i + 1, args.edits)
            saved = edit(name, parent, path, content)
            inputs[name] = (saved, head, args.edits + 1)
            if i < args.aliases:
                alias = f"b{b}-alias{i:04d}"
                cli("fork", saved, alias)
                inputs[alias] = inputs[name]
                branches[alias] = i
        for a, c in itertools.combinations(sorted(branches), 2):
            if branches[a] != branches[c]:
                expected[a, c] = (args.edits, keys)
    return head, inputs, expected


def validate(raw, head, inputs, expected):
    report = json.loads(raw)
    rows = report["deltas"]
    if report["head"] != head or len(rows) != len(inputs):
        raise ValueError("head or ref count changed")
    observed = {r["name"]: (r["id"], r["base_oid"], r["ops"]) for r in rows}
    if observed != inputs or any(r["landed"] or r["behind_head"] != (r["base_oid"] != head)
                                 or r["conflicts"] for r in rows):
        raise ValueError("unexpected pin, base, op count or classification")
    pairs = [(tuple(r["deltas"]), (r["conflicts"], sorted(r["keys"])))
             for r in report["radar"]]
    if pairs != sorted(expected.items()):
        raise ValueError(f"incorrect conflict matrix ({len(pairs)} vs {len(expected)} pairs)")


def measure(binary, repo, env):
    # wait4 returns per-invocation usage. Cumulative RUSAGE_CHILDREN high-water
    # marks cannot separate successive binaries. Temporary files avoid pipe limits.
    with tempfile.TemporaryFile(dir=repo.parent) as out, tempfile.TemporaryFile(dir=repo.parent) as err:
        load = os.getloadavg()
        start = time.perf_counter_ns()
        with subprocess.Popen([binary, "status", "--json"], cwd=repo, env=env,
                              stdout=out, stderr=err) as proc:
            _, status, usage = os.wait4(proc.pid, 0)
            elapsed = time.perf_counter_ns() - start
            proc.returncode = os.waitstatus_to_exitcode(status)
        out.seek(0)
        err.seek(0)
        stderr = err.read().decode(errors="replace")
        if proc.returncode:
            raise RuntimeError(f"status exited {proc.returncode}: {stderr[-1024:]}")
        phases = [json.loads(line[len("[vepo status] "):]) for line in stderr.splitlines()
                  if line.startswith("[vepo status] {")]
        if len(phases) > 1:
            raise ValueError("multiple status timing records")
        return out.read(), dict(wall_ms=elapsed / 1e6, cpu_ms=(usage.ru_utime + usage.ru_stime) * 1e3,
                                max_rss_bytes=usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024),
                                load=load, phases_us=phases[0] if phases else None)


def bench(args, root):
    args.repo = root / "repo"
    args.repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_STATUS_TIMINGS="1",
               GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",
               GIT_COMMITTER_DATE="2000-01-01T00:00:00Z", LC_ALL="C")

    def run(*command, **kw):
        return subprocess.check_output(command, cwd=args.repo, env=env, timeout=60, **kw)

    binaries = [args.reference, *args.candidate]
    variants = [dict(version=run(b, "--version").decode().strip(), sha256=digest(b),
                     samples=[]) for b in binaries]
    head, inputs, expected = fixture(args, run)
    # One warmup each, then rotate the first position on every measured round.
    baseline = None
    for turn in range(-1, args.rounds):
        for position in range(len(binaries)):
            idx = (position + max(turn, 0)) % len(binaries)
            raw, sample = measure(binaries[idx], args.repo, env)
            if baseline is None:
                validate(raw, head, inputs, expected)
                baseline = raw
            elif raw != baseline:
                raise ValueError(f"status output differs in variant {idx}, round {turn}")
            if turn >= 0:
                variants[idx]["samples"].append(dict(position=position, **sample))
    for binary, variant in zip(binaries, variants):
        if digest(binary) != variant["sha256"]:
            raise ValueError("executable changed during measurement")
        samples = variant["samples"]
        phases = samples[0]["phases_us"]
        if any((s["phases_us"] or {}).keys() != (phases or {}).keys() for s in samples):
            raise ValueError("inconsistent phase instrumentation")
        variant["median_phases_us"] = {
            phase: statistics.median(s["phases_us"][phase] for s in samples)
            for phase in phases
        } if phases else None
        walls = sorted(s["wall_ms"] for s in samples)
        variant.update(median_ms=statistics.median(walls),
                       p95_ms=walls[math.ceil(.95 * len(walls)) - 1],
                       median_cpu_ms=statistics.median(s["cpu_ms"] for s in samples),
                       max_rss_bytes=max(s["max_rss_bytes"] for s in samples))
    return dict(platform=platform.platform(), cpus=os.cpu_count(), git=run("git", "--version").decode().strip(),
                fixture=dict(head=head, bases=args.bases, depth=args.depth, fanout=args.fanout,
                             edits=args.edits, aliases=args.aliases, peers=args.peers,
                             refs=len(inputs), pairs=len(expected)),
                stdout_bytes=len(baseline), stdout_sha256=hashlib.sha256(baseline).hexdigest(),
                variants=variants)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, action="append", required=True)
    for key, default, low, high in [
        ("rounds", 10, 1, 100), ("bases", 2, 1, 48), ("depth", 4, 1, 16),
        ("fanout", 32, 2, 96), ("edits", 6, 1, 32), ("aliases", 2, 0, 16), ("peers", 4, 0, 32),
    ]:
        parser.add_argument("--" + key, type=int, default=default, choices=range(low, high+1),
                            metavar=f"{low}..{high}")
    args = parser.parse_args()
    if args.aliases > args.fanout or len(args.candidate) > 8:
        parser.error("aliases cannot exceed fanout; maximum eight candidates")
    if args.bases * (args.fanout + args.aliases) ** 2 * args.edits > 240_000:
        parser.error("reduce fanout, bases or edits to keep the warning matrix bounded")
    args.reference = args.reference.resolve(strict=True)
    args.candidate = [c.resolve(strict=True) for c in args.candidate]
    with tempfile.TemporaryDirectory(suffix=".noindex") as tmp:
        print(json.dumps(bench(args, Path(tmp).resolve()), indent=2))
