#!/usr/bin/env python3
"""Verified kernel lifecycle, including first Git, two searches and teardown."""
import argparse
import contextlib
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import uuid

from git_workflow_bench import Env, FIXTURES, ensure_fixture, machine, tool_versions
from slot_research import SOURCE, fixture, phases
from slot_snapshot_bench import Images, MAC, digest, elapsed, run, used


def nearest(repo, target, trees, env):
    """Find a cached ancestor by edge count, including second parents.

    The donor set deliberately excludes the exact seed in the roll trial.
    Return no donor when the bounded history window has no match.
    """
    history = run(repo, "git", "log", "-128", "--format=%H %T %P", target, env=env)
    nodes = {}
    for line in history.decode().splitlines():
        commit, tree, *parents = line.split()
        nodes[commit] = (tree, parents)
    queue = deque([(target, 0)])
    seen = set()
    while queue:
        rev, distance = queue.popleft()
        if rev in seen or rev not in nodes:
            continue
        seen.add(rev)
        tree, parents = nodes[rev]
        if tree in trees:
            return tree, distance
        queue.extend((parent, distance + 1) for parent in parents)
    return None


def measured(root, env, row, name, *cmd):
    # wait4 reports peak RSS for this command, unlike the cumulative
    # high-water mark returned by getrusage(RUSAGE_CHILDREN).
    start = time.perf_counter()
    with tempfile.TemporaryFile() as log:
        with subprocess.Popen(cmd, cwd=root, stdout=log, env=env) as child:
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, cmd)
        log.seek(0)
        output = log.read()
    row[name + "_ms"] = elapsed(start)
    row[name + "_rss_mb"] = round(usage.ru_maxrss * (1 if MAC else 1024) / 1e6, 3)
    return output


def lease_rss(repo, lease):
    for path in (repo / ".vepo/leases").glob("*.json"):
        meta = json.loads(path.read_text())
        if meta["delta"] == lease:
            rss = run(repo, "ps", "-p", str(meta["pid"]), "-o", "rss=")
            return round(int(rss) * 1024 / 1e6, 3)
    raise RuntimeError("missing lease")


def workload(root, env, row, binary, target, source):
    start = time.perf_counter()
    content = (root / SOURCE).read_bytes()
    row["read_ms"] = elapsed(start)
    if content != source:
        raise RuntimeError("wrong generator")
    if measured(root, env, row, "git", "git", "show", ":" + SOURCE) != source:
        raise RuntimeError("wrong index")
    search = ("rg", "--no-config", "--no-ignore", "--hidden", "--sort", "path",
              "--color", "never", "-n", "-F", "crc64", "lib")
    first = measured(root, env, row, "search", *search)
    if measured(root, env, row, "repeat", *search) != first:
        raise RuntimeError("recursive search changed")
    measured(root, env, row, "compile", "cc", "-O2", SOURCE, "-o", binary)
    output = measured(root, env, row, "run", binary)
    start = time.perf_counter()
    count, tree = digest(root)
    row["scan_ms"] = elapsed(start)
    if run(root, "git", "rev-parse", "HEAD", env=env).decode().strip() != target:
        raise RuntimeError("wrong HEAD")
    return dict(files=count, tree=tree, matches=len(first.splitlines()),
                search=hashlib.sha256(first).hexdigest(), output=hashlib.sha256(output).hexdigest())


def report(data):
    lines = ["# Kernel lifecycle", "", "Medians in ms or decimal MB. Total includes normal teardown. "
             "Reset discards native pools and per-case caches after release.", "",
             "| Method | n | Open | Read | Git | Search | Repeat | Compile | Run | Scan | Teardown | Total | Reset |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    memory = ["", "| Method | Lease RSS at open | Lease RSS at end | Git peak | Search peak | Compiler peak | Disk at open | Disk before release | Disk after release |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for method in dict.fromkeys(s["method"] for s in data["samples"]):
        rows = [s for s in data["samples"] if s["method"] == method]

        def cells(keys):
            return " | ".join(f"{statistics.median(r[k] for r in rows):.2f}" if keys_present(rows, k)
                              else "—" for k in keys)
        times = "open read git search repeat compile run scan teardown lifecycle reset".split()
        lines.append(f"| {method} | {len(rows)} | " + cells([k + "_ms" for k in times]) + " |")
        memory.append(f"| {method} | " + cells(["lease_open_mb", "lease_end_mb", "git_rss_mb",
                       "search_rss_mb", "compile_rss_mb", "open_mb", "end_mb", "released_mb"]) + " |")
    return "\n".join(lines + memory + [""] + [f"- FAILED {f}" for f in data["failures"]]) + "\n"


def keys_present(rows, key):
    return all(key in r for r in rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vepo", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reuse", type=Path, required=True)
    p.add_argument("--cache", type=Path, default=Path.home() / ".cache/vepo-bench/fixtures")
    p.add_argument("--size", choices=("1000", "10000", "full"), default="full")
    p.add_argument("--iterations", type=int, default=3)
    p.add_argument("--sudo-delete", action="store_true")
    args = p.parse_args()
    if args.iterations < 1:
        p.error("positive iteration count required")
    if subprocess.run(["pgrep", "-f", "git_workflow_bench"], stdout=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError("another benchmark is running")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    fx = FIXTURES["linux"]
    e = Env(fx, ensure_fixture(fx, args.cache.resolve()), out / "work", args.vepo.resolve())
    repo, info, modified, reused = fixture(e, args.reuse.resolve(), args.size)
    parent, target = info["parent"], info["target"]
    env = dict(e.env, VEPO_SLOT_TRACE="1", VEPO_LAZY_SLOT="0", VEPO_SLOT_PREFETCH="0")
    source = modified.encode()
    binary = e.work / "crc64"
    expected = workload(repo, env, {}, binary, target, source)
    header = "include/linux/kernel.h"
    outside = (repo / header).read_bytes() if args.size == "full" else None
    data = dict(machine=machine(), tools=tool_versions(e.vepo), **info, reused=reused,
                expected=expected, iterations=args.iterations, samples=[], builds=[], failures=[])
    images = Images(e.work, args.sudo_delete)
    trees = {rev: e.git(repo, "rev-parse", rev + "^{tree}").stdout.strip() for rev in (parent, target)}
    warm = e.work / "warm"
    prefix = "life-" + uuid.uuid4().hex[:8]
    worker, previous, requested = [prefix + suffix for suffix in ("-worker", "-old", "-new")]
    live_env = dict(env, VEPO_SKELETON_DIR=str(e.work / "resident"))
    methods = ["plain", "sparse", "native", "lazy", "graph", "snapshot", "snapshot+roll", "warm", "live"]
    virtual = ("lazy", "graph")

    def record():
        (out / "results.json").write_text(json.dumps(data, indent=2) + "\n")
        (out / "leaderboard.md").write_text(report(data))

    def live_command(*cmd):
        return run(repo, e.vepo, *cmd, env=live_env).decode().strip()

    @contextlib.contextmanager
    def resident():
        live_command("new", requested)
        live_command("fork", requested, previous)
        live_command("edit", previous, SOURCE, "--replace", "child tree generated",
                     "--with", "previous worker output")
        live_command("fork", previous, worker)
        before = used(out)
        start = time.perf_counter()
        path = Path(live_command("slot", "create", worker))
        data["resident"] = dict(open_ms=elapsed(start), disk_mb=(used(out) - before) / 1e6)
        try:
            if b"previous worker output" not in (path / SOURCE).read_bytes():
                raise RuntimeError("wrong resident state")
            yield path
        finally:
            start = time.perf_counter()
            live_command("slot", "remove", worker)
            live_command("drop", worker, previous, requested)
            data["resident"]["shutdown_ms"] = elapsed(start)
            record()

    @contextlib.contextmanager
    def directory(method, label, row, scratch):
        if method == "live":
            live_command("fork", requested, worker, "--force")
            live_command("slot", "sync", worker)
            try:
                yield live_root
            finally:
                live_command("fork", previous, worker, "--force")
                live_command("slot", "sync", worker)
                if b"previous worker output" not in (live_root / SOURCE).read_bytes():
                    raise RuntimeError("failed to return worker to parent")
            return
        if method == "plain":
            yield repo
            return
        if method == "sparse":
            root = e.work / "sparse"
            e.git(repo, "worktree", "add", "-q", "--detach", "--no-checkout", str(root), target)
            try:
                e.git(root, "sparse-checkout", "set", "--cone", "lib")
                e.git(root, "checkout", "-q")
                yield root
            finally:
                e.git(repo, "worktree", "remove", "--force", str(root))
            return
        with contextlib.ExitStack() as stack:
            pool = warm if method == "warm" else scratch / "pool"
            if method.startswith("snapshot"):
                key = trees[target]
                if method == "snapshot+roll":
                    before = time.perf_counter()
                    choice = nearest(repo, target, {trees[parent]}, env)
                    if not choice:
                        raise RuntimeError("no donor found")
                    key, row["edges"] = choice
                    row["select_ms"] = elapsed(before)
                pool = stack.enter_context(images.fork(key, row))
            opts = dict(env, VEPO_SKELETON_DIR=str(pool), VEPO_CACHE_DIR=str(scratch / "cache"),
                        VEPO_INDEX_DIR=str(scratch / "index"), VEPO_DEP_CACHE_DIR=str(scratch / "deps"),
                        VEPO_LAZY_SLOT="1" if method in virtual else "0",
                        VEPO_SLOT_PREFETCH="1" if method == "graph" else "0", VEPO_SLOT_ENTRY=SOURCE)
            root = Path(run(repo, e.vepo, "slot", "create", label, "--base", target, env=opts).decode().strip())
            try:
                if method in virtual:
                    if not (root / ".git").is_file():
                        raise RuntimeError("virtual path fell back")
                elif root.resolve() != (pool / repo.name / "slot-0").resolve():
                    raise RuntimeError("wrong native directory")
                yield root
            finally:
                run(repo, e.vepo, "slot", "remove", label, env=opts)
                run(repo, e.vepo, "drop", label, env=opts)
            if method in virtual and root.exists():
                raise RuntimeError("mount still present after release")

    def sample(method, label):
        lease = worker if method == "live" else label
        scratch = e.work / label
        row = dict(method=method, label=label)
        before = used(out)
        start = time.perf_counter()
        with directory(method, label, row, scratch) as root:
            row["open_ms"] = elapsed(start)
            row["open_mb"] = (used(out) - before) / 1e6
            if method not in ("plain", "sparse"):
                row["lease_open_mb"] = lease_rss(repo, lease)
            if workload(root, env, row, binary, target, source) != expected:
                raise RuntimeError("output, search or tree mismatch")
            if method != "sparse" and outside is not None and (root / header).read_bytes() != outside:
                raise RuntimeError("incorrect out-of-cone header")
            if method.startswith("snapshot") and not (root / ".git/objects/info/alternates").is_file():
                raise RuntimeError("donor was not used")
            if method not in ("plain", "sparse"):
                row["lease_end_mb"] = lease_rss(repo, lease)
                if method != "live":
                    row.update(phases(repo, label))
                if (method == "graph") != ("prefetch_ms" in row):
                    raise RuntimeError("incorrect prefetch mode")
            row["end_mb"] = (used(out) - before) / 1e6
            teardown = time.perf_counter()
        row["teardown_ms"] = elapsed(teardown)
        row["lifecycle_ms"] = elapsed(start)
        row["released_mb"] = (used(out) - before) / 1e6
        reset = time.perf_counter()
        if scratch.exists():
            shutil.rmtree(scratch)
        row["reset_ms"] = elapsed(reset)
        print(label, round(row["lifecycle_ms"]), "ms", flush=True)
        return row

    with contextlib.ExitStack() as cleanup:
        for rev in (target, parent):
            key = trees[rev]
            before = used(out)
            start = time.perf_counter()
            images.build(key, repo, rev, env)
            cleanup.callback(images.remove, key)
            build = dict(tree=key, ms=elapsed(start), disk_mb=(used(out) - before) / 1e6)
            data["builds"].append(build)
            record()
            if rev == target:
                build["first"] = sample("snapshot", "first-image")
                build["first_lifecycle_ms"] = elapsed(start)
                record()
        data["builds"].append(sample("warm", "prepare-warm"))
        record()
        live_root = cleanup.enter_context(resident())
        for i in range(args.iterations):
            offset = i * 4 % len(methods)
            order = methods[offset:] + methods[:offset]
            for method in order:
                label = method.replace("+", "-") + "-" + str(i)
                try:
                    data["samples"].append(sample(method, label))
                except Exception as exc:
                    data["failures"].append(dict(label=label, error=str(exc)))
                    print("FAILED", label, exc, flush=True)
                record()
    print(report(data), flush=True)
    if data["failures"]:
        return 1
    shutil.rmtree(out / "work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
