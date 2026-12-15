#!/usr/bin/env python3
"""Kernel-only native snapshot experiment. Use a new scratch directory.

The input is the suite's pinned linux checkout. All competitors open the same
one-commit successor. Install a private image into an otherwise empty pool
before asking the production Slot code to roll it forward and start a lease.
"""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time

from git_workflow_bench import Env, FIXTURES, GIT_ID, ensure_fixture, machine, tool_versions

MAC = sys.platform == "darwin"
SOURCE = "lib/crc/gen_crc64table.c"


def run(cwd, *cmd, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=subprocess.PIPE).stdout


def elapsed(start):
    return round((time.perf_counter() - start) * 1000, 3)


def used(root):
    return shutil.disk_usage(root).used


def digest(root):
    # Include names so that a missing or renamed file also fails verification.
    h = hashlib.sha256()
    count = 0
    for parent, dirs, files in os.walk(root / "lib", onerror=fail):
        dirs.sort()
        for name in sorted(files):
            path = Path(parent) / name
            h.update(os.fsencode(path.relative_to(root)) + b"\0")
            h.update(hashlib.sha256(path.read_bytes()).digest())
            count += 1
    return count, h.hexdigest()


def fail(exc):
    raise exc


def execute(root, binary, env):
    start = time.perf_counter()
    run(root, "cc", "-O2", SOURCE, "-o", binary, env=env)
    output = run(root, binary, env=env)
    compile_ms = elapsed(start)
    start = time.perf_counter()
    tree = digest(root)
    scan_ms = elapsed(start)
    return (output, tree), compile_ms, scan_ms


class Images:
    """Only detached APFS images and read-only btrfs subvolumes are donors."""

    def __init__(self, work, sudo_delete=False):
        self.work = work
        self.sudo_delete = sudo_delete

    def file(self, key):
        return self.work / (key + (".sparseimage" if MAC else ""))

    @contextlib.contextmanager
    def mount(self, key):
        if not MAC:
            yield self.file(key)
            return
        point = self.work / (key + ".mnt")
        point.mkdir()
        run(self.work, "hdiutil", "attach", "-nobrowse", "-noverify", "-mountpoint", point, self.file(key))
        try:
            if not point.is_mount():
                raise RuntimeError(f"image missing at {point}")
            yield point
        finally:
            run(self.work, "hdiutil", "detach", point)
            if point.exists():
                point.rmdir()

    def seed(self, pool, repo, commit, env):
        slot = pool / repo.name / "slot-0"
        # Isolated refs/index, only the Git object store is shared.
        run(self.work, "git", "clone", "-qs", "--no-checkout", repo, slot, env=env)
        run(slot, "git", "checkout", "-q", "--detach", commit, env=env)
        (slot / ".git/info/exclude").write_text("/.vepo-*\n")
        (slot / ".vepo-skeleton-ready").write_text(commit)

    def build(self, key, repo, commit, env):
        if MAC:
            run(self.work, "hdiutil", "create", "-quiet", "-type", "SPARSE", "-size", "5g",
                "-fs", "Case-sensitive APFS", "-volname", "vepo-seed", self.file(key))
        else:
            run(self.work, "btrfs", "subvolume", "create", self.file(key))
        with self.mount(key) as pool:
            self.seed(pool, repo, commit, env)
        if not MAC:
            run(self.work, "btrfs", "property", "set", "-ts", self.file(key), "ro", "true")

    @contextlib.contextmanager
    def fork(self, key):
        dst = self.file("active")
        if MAC:
            clone = ctypes.CDLL(None, use_errno=True).clonefile
            if clone(os.fsencode(self.file(key)), os.fsencode(dst), 0):
                raise OSError(ctypes.get_errno(), "clonefile failed")
        else:
            run(self.work, "btrfs", "subvolume", "snapshot", self.file(key), dst)
        try:
            with self.mount("active") as pool:
                yield pool
        finally:
            self.remove("active")

    def remove(self, key):
        if MAC:
            if (self.work / (key + ".mnt")).exists():
                raise RuntimeError("refusing to delete an attached image")
            self.file(key).unlink()
        else:
            prefix = ["sudo", "-n"] if self.sudo_delete else []
            run(self.work, *prefix, "btrfs", "subvolume", "delete", self.file(key))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/vepo-bench/fixtures")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sudo-delete", action="store_true",
                        help="use sudo -n only to delete this run's btrfs subvolumes")
    parser.add_argument("--iterations", type=int, default=5)
    args = parser.parse_args()
    if subprocess.run(["pgrep", "-f", "git_workflow_bench"], stdout=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError("workflow benchmark is running")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    fx = FIXTURES["linux"]
    pristine = ensure_fixture(fx, args.cache.resolve())
    e = Env(fx, pristine, out / "work", args.vepo.resolve())
    repo = e.copy("host")
    env = e.env.copy()
    env.pop("VEPO_BENCH_LAZY_SLOT", None)
    parent = e.git(repo, "rev-parse", "HEAD").stdout.strip()
    original = (repo / SOURCE).read_text()
    modified = original.replace("this file is generated", "child tree generated")
    if original == modified:
        raise RuntimeError("CRC generator fixture changed")
    (repo / SOURCE).write_text(modified)
    stamp = e.git(repo, "show", "-s", "--format=%cI", parent).stdout.strip()
    run(repo, "git", *GIT_ID, "commit", "-qm", "change CRC banner", "--", SOURCE,
        env=dict(env, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp))
    target = e.git(repo, "rev-parse", "HEAD").stdout.strip()
    e.v(repo, "init")
    images = Images(e.work, args.sudo_delete)
    binary = e.work / "crc64"
    expected, _, _ = execute(repo, binary, env)
    if b"child tree generated" not in expected[0]:
        raise RuntimeError("incorrect generator output")
    seeds = {base: e.git(repo, "rev-parse", base + "^{tree}").stdout.strip() for base in (parent, target)}
    data = dict(machine=machine(), tools=tool_versions(e.vepo), parent=parent, target=target,
                trees=seeds, files=expected[1][0], digest=expected[1][1],
                output=hashlib.sha256(expected[0]).hexdigest(), builds=[], samples=[], failures=[])

    def record():
        (out / "results.json").write_text(json.dumps(data, indent=2) + "\n")

    @contextlib.contextmanager
    def sparse():
        root = e.work / "sparse"
        e.git(repo, "worktree", "add", "-q", "--detach", "--no-checkout", str(root), target)
        try:
            e.git(root, "sparse-checkout", "set", "--cone", "lib")
            e.git(root, "checkout", "-q")
            yield root
        finally:
            e.git(repo, "worktree", "remove", "--force", str(root))

    @contextlib.contextmanager
    def slot(method, label, row):
        slot_env = dict(env, VEPO_LAZY_SLOT="1" if method == "lazy" else "0")
        with contextlib.ExitStack() as stack:
            if method.startswith("snapshot"):
                rev = parent if method == "snapshot+roll" else target
                start = time.perf_counter()
                pool = stack.enter_context(images.fork(seeds[rev]))
                row["snapshot_ms"] = elapsed(start)
                slot_env["VEPO_SKELETON_DIR"] = str(pool)
            else:
                pool = idle if method == "idle+roll" else e.work / ("pool-" + label)
                slot_env["VEPO_SKELETON_DIR"] = str(pool)
            start = time.perf_counter()
            root = Path(run(repo, e.vepo, "slot", "create", label, "--base", target, env=slot_env).decode().strip())
            row["lease_ms"] = elapsed(start)
            try:
                if method == "lazy" and not (root / ".git").is_file():
                    raise RuntimeError("lazy trial fell back")
                if method != "lazy" and root.resolve() != (pool / repo.name / "slot-0").resolve():
                    raise RuntimeError("snapshot was not acquired")
                yield root
            finally:
                run(repo, e.vepo, "slot", "remove", label, env=slot_env)
                run(repo, e.vepo, "drop", label, env=slot_env)

    for rev in (target, parent):
        key = seeds[rev]
        before = used(out)
        start = time.perf_counter()
        images.build(key, repo, rev, env)
        build = dict(tree=key, ms=elapsed(start), disk_mb=(used(out) - before) / 1e6)
        if rev == target:
            # The first sample includes creating the entire golden image.
            with slot("snapshot", "first-ever", build) as root:
                build["first_open_ms"] = elapsed(start)
                build["first_disk_mb"] = (used(out) - before) / 1e6
                actual, build["compile_ms"], build["scan_ms"] = execute(root, binary, env)
                if actual != expected or e.git(root, "show", ":" + SOURCE).stdout != modified:
                    raise RuntimeError("incorrect first snapshot")
        data["builds"].append(build)
        print("seed", build, flush=True)
        record()

    # Separate no-image control. Each timing starts with one clean,
    # idle Slot at the parent commit. Reset it outside the timed interval.
    idle = e.work / "idle"
    images.seed(idle, repo, parent, env)
    idle_root = idle / repo.name / "slot-0"

    methods = ["plain", "sparse", "lazy", "snapshot", "snapshot+roll", "idle+roll"]
    for i in range(args.iterations + 1):
        # Rotate first position, discard one full warmup round.
        offset = i % len(methods)
        for method in methods[offset:] + methods[:offset]:
            label = method.replace("+", "-") + f"-{i}"
            row = dict(method=method, iteration=i)
            try:
                if method == "idle+roll":
                    run(idle_root, "git", "checkout", "-q", "--detach", parent, env=env)
                    (idle_root / ".vepo-skeleton-ready").write_text(parent)
                before = used(out)
                start = time.perf_counter()
                cm = (contextlib.nullcontext(repo) if method == "plain" else
                      sparse() if method == "sparse" else slot(method, label, row))
                with cm as root:
                    row["open_ms"] = elapsed(start)
                    row["disk_mb"] = (used(out) - before) / 1e6
                    result, row["compile_ms"], row["scan_ms"] = execute(root, binary, env)
                    row["total_ms"] = elapsed(start)
                    if result != expected:
                        raise RuntimeError("wrong generated table or lib tree")
                    if e.git(root, "rev-parse", "HEAD").stdout.strip() != target:
                        raise RuntimeError("wrong HEAD")
                    if e.git(root, "show", ":" + SOURCE).stdout != modified:
                        raise RuntimeError("wrong index")
                    if method.startswith("snapshot") or method == "idle+roll":
                        if (root / ".vepo-skeleton-ready").read_text().strip() != target:
                            raise RuntimeError("wrong ready marker")
                        if not (root / ".git/objects/info/alternates").is_file():
                            raise RuntimeError("snapshot rebuilt from scratch")
                if i:
                    data["samples"].append(row)
                print(row, flush=True)
            except Exception as error:
                data["failures"].append(dict(method=method, iteration=i, error=str(error)))
                print("FAILED", data["failures"][-1], flush=True)
            record()
    for key in seeds.values():
        images.remove(key)
    for method in methods:
        group = [s for s in data["samples"] if s["method"] == method]
        if group:
            print(method, {k: statistics.median(s[k] for s in group) for k in group[0]
                           if k not in ("method", "iteration")})
    if data["failures"]:
        return 1
    shutil.rmtree(out / "work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
