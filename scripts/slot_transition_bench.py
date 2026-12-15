#!/usr/bin/env python3
"""Time an exclusive worker's transition to an existing Delta through a passing CRC test."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import time
import uuid

from git_workflow_bench import Env, FIXTURES, ensure_fixture, machine
from slot_research import SOURCE, fixture, phases
from slot_snapshot_bench import elapsed, run

SHARED = ("lib/crc/Kconfig", "lib/crc/Makefile")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/vepo-bench/fixtures")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reuse", type=Path, required=True)
    parser.add_argument("--size", choices=("1000", "10000", "full"), default="full")
    parser.add_argument("--iterations", type=int, default=3)
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("positive iteration count required")
    if subprocess.run(["pgrep", "-f", "git_workflow_bench"], stdout=subprocess.DEVNULL).returncode == 0:
        raise RuntimeError("workflow benchmark is running")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    fx = FIXTURES["linux"]
    e = Env(fx, ensure_fixture(fx, args.cache.resolve()), out / "work", args.vepo.resolve())
    e.env.update(VEPO_SLOT_TRACE="1", VEPO_LAZY_SLOT="0")
    repo, info, source, reused = fixture(e, args.reuse.resolve(), args.size)

    # Never repoint a user's Delta. All three refs are unique to this private run.
    prefix = "crc-" + uuid.uuid4().hex[:10] + "-"
    a, b, worker = [prefix + suffix for suffix in ("a", "b", "worker")]

    def v(*cmd):
        return e.v(repo, *cmd).stdout.strip()

    def start():
        return Path(v("slot", "create", worker))

    def lease_pid():
        for path in (repo / ".vepo/leases").glob("*.json"):
            meta = json.loads(path.read_text())
            if meta["delta"] == worker:
                return meta["pid"]
        raise RuntimeError("missing live lease")

    def test(root):
        binary = e.work / "generator"
        run(root, "cc", "-O2", SOURCE, "-o", binary, env=e.env)
        return run(root, binary, env=e.env)

    original = test(repo)
    old, new = "child tree generated", "live transition verified"
    expected = original.replace(old.encode(), new.encode())
    if expected == original:
        raise RuntimeError("fixture has no distinguishing banner")
    common = {}
    v("new", a)
    for path in SHARED:
        before = (repo / path).read_text()
        marker = "cyclic redundancy check"
        if before.count(marker) != 1:
            raise RuntimeError("fixture changed")
        common[path] = before.replace(marker, "CRC test")
        v("edit", a, path, "--replace", marker, "--with", "CRC test")
    v("fork", a, b)
    v("edit", b, SOURCE, "--replace", old, "--with", new)
    v("fork", a, worker)
    t = time.perf_counter()
    root = start()
    data = dict(machine=machine(), **info, reused=reused, initial_open_ms=elapsed(t),
                expected_sha256=hashlib.sha256(expected).hexdigest(), samples=[])

    def verify_files(b_active):
        if any((root / path).read_text() != contents for path, contents in common.items()):
            raise RuntimeError("wrong inherited edits")
        if (root / SOURCE).read_text() != (source.replace(old, new) if b_active else source):
            raise RuntimeError("wrong source revision")

    def identity(path):
        stat = path.stat()
        return stat.st_dev, stat.st_ino, stat.st_mtime_ns

    def record():
        (out / "results.json").write_text(json.dumps(data, indent=2) + "\n")

    active = True
    try:
        verify_files(False)
        if test(root) != original:
            raise RuntimeError("parent test failed")
        record()
        for i in range(args.iterations):
            for method in (("live", "reopen") if i % 2 == 0 else ("reopen", "live")):
                verify_files(False)
                pid = lease_pid()
                shared = [identity(root / p) for p in SHARED]
                index = identity(root / ".git/index")
                directory = root.stat().st_ino
                row = dict(iteration=i, method=method)
                begin = time.perf_counter()
                if method == "reopen":
                    v("slot", "remove", worker)
                    active = False
                row["release_ms"] = elapsed(begin) if method == "reopen" else 0
                ready = time.perf_counter()
                v("fork", b, worker, "--force")
                row["fork_ms"] = elapsed(ready)
                project = time.perf_counter()
                if method == "live":
                    v("slot", "sync", worker)
                else:
                    path = start()
                    active = True
                    if path != root:
                        raise RuntimeError("reopen used a different directory")
                row["project_ms"] = elapsed(project)
                row["ready_ms"] = elapsed(ready)
                test_start = time.perf_counter()
                if test(root) != expected:
                    raise RuntimeError("compiled table mismatch")
                verify_files(True)
                row["test_ms"] = elapsed(test_start)
                row["pass_ms"] = elapsed(ready)
                row["including_release_ms"] = elapsed(begin)
                row["same_pid"] = lease_pid() == pid
                row["same_index"] = index == identity(root / ".git/index")
                row["same_inherited_files"] = shared == [identity(root / p) for p in SHARED]
                if root.stat().st_ino != directory or row["same_pid"] != (method == "live"):
                    raise RuntimeError("wrong directory or lease lifetime")
                if method == "live" and not (row["same_index"] and row["same_inherited_files"]):
                    raise RuntimeError("live worker rewrote inherited state")
                if (e.git(root, "rev-parse", "HEAD").stdout.strip() != info["target"]
                        or e.git(root, "show", ":" + SOURCE).stdout != source):
                    raise RuntimeError("Delta changed the Git base or staged the edit")
                if method == "reopen":
                    row["watcher_ms"] = phases(repo, worker).get("watcher_ms")
                v("fork", a, worker, "--force")
                v("slot", "sync", worker)
                verify_files(False)
                data["samples"].append(row)
                record()
                print(row, flush=True)
    finally:
        if active:
            v("slot", "remove", worker)
        v("drop", worker, b, a)
    for method in ("live", "reopen"):
        rows = [s for s in data["samples"] if s["method"] == method]
        print(method, {k: statistics.median(r[k] for r in rows)
                       for k in ("ready_ms", "pass_ms", "including_release_ms")})
    shutil.rmtree(out / "work")


if __name__ == "__main__":
    main()
