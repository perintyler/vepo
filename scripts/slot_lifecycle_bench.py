#!/usr/bin/env python3
"""Verified kernel lifecycle, including first Git, two searches and teardown."""
import argparse
import contextlib
from collections import deque
import hashlib
import json
import os
import platform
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


METHODS = ("plain", "sparse", "native", "lazy", "graph", "snapshot", "snapshot+roll", "warm", "live")


def selection(raw):
    methods = raw.split(",")
    if set(methods) - set(METHODS) or len(set(methods)) != len(methods):
        raise argparse.ArgumentTypeError("choose distinct methods from " + ",".join(METHODS))
    return methods


def resume(previous, current):
    """Keep complete interleaved rounds. Preserve earlier partials as diagnostics."""
    for field in ("signature", "target", "methods", "tools", "expected"):
        if previous[field] != current[field]:
            raise ValueError(f"cannot resume with changed {field}")
    completed = previous["completed"]
    if completed > current["iterations"]:
        raise ValueError("requested fewer rounds than already completed")
    count = completed * len(current["methods"])
    current["samples"] = previous["samples"][:count]
    current["completed"] = completed
    current["history"] = previous.get("history", []) + [
        dict(machine=previous["machine"], completed=completed, partial=previous["samples"][count:],
             failures=previous["failures"], builds=previous["builds"], resident=previous.get("resident"))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vepo", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reuse", type=Path, required=True)
    p.add_argument("--cache", type=Path, default=Path.home() / ".cache/vepo-bench/fixtures")
    p.add_argument("--size", choices=("1000", "10000", "full"), default="full")
    p.add_argument("--iterations", type=int, default=3)
    p.add_argument("--methods", type=selection, default=list(METHODS),
                   help="comma-separated strategies, e.g. lazy,graph,sparse")
    p.add_argument("--resume", action="store_true", help="continue verified rounds in --out")
    p.add_argument("--reuse-images", action="store_true", help="keep prepared donors under --reuse")
    p.add_argument("--observe-live-seconds", type=int, default=0,
                   help="sample idle worker RSS, then measure first vepo grep after the timed samples")
    p.add_argument("--sudo-delete", action="store_true")
    args = p.parse_args()
    if args.observe_live_seconds and (args.methods != ["live"] or args.observe_live_seconds < 0):
        p.error("idle observation requires --methods live and a positive interval")
    if args.iterations < 1:
        p.error("positive iteration count required")
    if subprocess.run(["pgrep", "-f", "git_workflow_bench"], stdout=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError("another benchmark is running")
    out = args.out.resolve()
    previous_run = json.loads((out / "results.json").read_text()) if args.resume else None
    out.mkdir(parents=True, exist_ok=args.resume)
    invocation = uuid.uuid4().hex[:10]
    scratch_root = out / ("work-" + invocation)
    methods = args.methods
    setup = time.perf_counter()
    fx = FIXTURES["linux"]
    e = Env(fx, ensure_fixture(fx, args.cache.resolve()), scratch_root, args.vepo.resolve())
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
    prewarm = env.get("VEPO_SLOT_PREWARM") != "0"
    data.update(prewarm=prewarm, observe_live_seconds=args.observe_live_seconds)
    signature = hashlib.sha256()
    signature.update(str((prewarm, args.observe_live_seconds)).encode())
    for file in (args.vepo, Path(__file__), Path(__file__).with_name("slot_research.py"),
                 Path(__file__).with_name("slot_snapshot_bench.py"), Path(__file__).with_name("git_workflow_bench.py")):
        signature.update(file.read_bytes())
    signature.update(str((platform.node(), sys.platform, out.stat().st_dev, args.reuse_images)).encode())
    data.update(signature=signature.hexdigest(), methods=methods, completed=0, setup_ms=elapsed(setup))
    if previous_run is not None:
        resume(previous_run, data)
        if data["completed"] == args.iterations:
            print("All requested rounds are already complete.")
            shutil.rmtree(scratch_root)
            return 0
    image_home = repo.parent / "lifecycle-images" if args.reuse_images else e.work
    image_home.mkdir(exist_ok=True)
    if image_home.stat().st_dev != out.stat().st_dev:
        p.error("keep images and scratch on the same volume")
    images = Images(image_home, args.sudo_delete)
    trees = {rev: e.git(repo, "rev-parse", rev + "^{tree}").stdout.strip() for rev in (parent, target)}
    warm = e.work / "warm"
    prefix = "life-" + invocation
    worker, previous, requested = [prefix + suffix for suffix in ("-worker", "-old", "-new")]
    live_env = dict(env, VEPO_SKELETON_DIR=str(e.work / "resident"))
    virtual = ("lazy", "graph")

    def record():
        tmp = out / "results.json.tmp"
        tmp.write_text(json.dumps(data, indent=2) + "\n")
        tmp.replace(out / "results.json")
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
            if args.observe_live_seconds:
                data["resident"]["idle_rss_mb"] = [lease_rss(repo, worker)]
                for _ in range(args.observe_live_seconds):
                    time.sleep(1)
                    data["resident"]["idle_rss_mb"].append(lease_rss(repo, worker))
            yield path
            if args.observe_live_seconds:
                # Search the requested Delta after the worker has returned to
                # its previous state. Check the exact generated source path.
                index = Path(live_env["VEPO_INDEX_DIR"])
                data["resident"]["index_mb"] = sum(f.stat().st_size for f in index.rglob("*.tri")) / 1e6
                start = time.perf_counter()
                hits = live_command("grep", requested, "child tree generated")
                data["resident"]["grep_ms"] = elapsed(start)
                if SOURCE not in hits or "child tree generated" not in hits:
                    raise RuntimeError("missing generator match")
                # Cold grep can return before its detached builder atomically
                # publishes the index. Never race that writer during cleanup.
                wait = time.perf_counter()
                while not any(index.rglob(target[:16] + ".tri")):
                    if elapsed(wait) > 120_000:
                        raise RuntimeError("background index did not finish, preserving scratch")
                    time.sleep(0.05)
                data["resident"]["post_grep_index_wait_ms"] = elapsed(wait)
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
        record()
        for method, rev in (("snapshot", target), ("snapshot+roll", parent)):
            if method not in methods:
                continue
            key = trees[rev]
            metadata = image_home / (key + ".json")
            if args.reuse_images and metadata.is_file() and images.file(key).exists():
                original = json.loads(metadata.read_text())
                if original["repo"] != str(repo) or original["tree"] != key or original["commit"] != rev:
                    raise RuntimeError("image belongs to a different fixture")
                data["builds"].append(dict(original, reused=True))
                record()
                continue
            before = used(out)
            start = time.perf_counter()
            images.build(key, repo, rev, env)
            build = dict(tree=key, ms=elapsed(start), disk_mb=(used(out) - before) / 1e6, reused=False)
            if args.reuse_images:
                metadata.write_text(json.dumps(dict(build, repo=str(repo), commit=rev)))
            else:
                cleanup.callback(images.remove, key)
            data["builds"].append(build)
            record()
            if rev == target:
                build["first"] = sample("snapshot", "first-image-" + invocation)
                build["first_lifecycle_ms"] = elapsed(start)
                record()
        if "warm" in methods:
            data["builds"].append(sample("warm", "prepare-warm-" + invocation))
            record()
        if "live" in methods:
            live_root = cleanup.enter_context(resident())
        for i in range(data["completed"], args.iterations):
            offset = i * (4 if len(methods) == 9 else 1) % len(methods)
            order = methods[offset:] + methods[:offset]
            for method in order:
                label = prefix + "-" + method.replace("+", "-") + "-" + str(i)
                try:
                    data["samples"].append(sample(method, label))
                except Exception as exc:
                    data["failures"].append(dict(label=label, error=str(exc)))
                    print("FAILED", label, exc, flush=True)
                record()
            if not data["failures"]:
                data["completed"] = i + 1
                record()
            if (out / "pause").exists():
                print("Stopping at a round boundary. Remove the pause file before --resume.", flush=True)
                break
    print(report(data), flush=True)
    if data["failures"]:
        return 1
    shutil.rmtree(scratch_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
