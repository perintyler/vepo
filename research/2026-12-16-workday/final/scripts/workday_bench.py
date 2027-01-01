#!/usr/bin/env python3
"""Exploratory fixed-concurrency, rotating task benchmark. See docs/WORKDAY.md."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

import bench_guard
from git_workflow_bench import FIXTURES, TunedGit
from proc_sampler import Sampler

PINS = {
    "rg": ("4649aa9700619f94cf9c66876e9549d83420e16c", "crates/core/flags/hiargs.rs"),
    "linux": (FIXTURES["linux"].commit, "lib/string.c"),
    "vue": (FIXTURES["vue"].commit, "packages/shared/src/general.ts"),
}
METHODS = ("vepo", "retained", "recycled", "sparse", "plain", "jj", "wt", "live")
CLOCK = time.perf_counter


def schedule(n, visits):
    """Prime every task. Return to each pair twice before rotating to the next pair."""
    width = min(2, n)
    if n < 1 or n % width or visits < 1:
        raise ValueError("use one task or an even number, and at least one visit")
    return list(range(n)), [(i // (2 * width) * width + i % width) % n for i in range(visits)]


def verify(actual, expected):
    if actual != expected:
        raise ValueError(f"wrong task bytes: expected {expected[-48:]!r}, got {actual[-48:]!r}")


def used(root):
    return shutil.disk_usage(root).used


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


class Day:
    def __init__(self, args, work, method, n):
        self.args, self.work, self.method, self.n = args, work, method, n
        self.repo = work / "main"
        self.pin, self.rel = PINS[args.fixture]
        if args.execute and args.fixture == "linux":
            self.rel = "lib/crc/gen_crc64table.c"
        self.active, self.paths, self.expected = {}, {}, {}
        self.calls = []
        self.cleanups = []
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("VEPO_", "GIT_", "JJ_", "XDG_"))}
        self.env.update(HOME=str(work), VEPO_DATA_DIR=str(work / "events"), VEPO_EVENTS="off",
                        GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Workday", GIT_COMMITTER_NAME="Workday",
                        GIT_AUTHOR_EMAIL="workday@example.org", GIT_COMMITTER_EMAIL="workday@example.org",
                        JJ_USER="Workday", JJ_EMAIL="workday@example.org", VEPO_NO_SHIM="1",
                        WORKTRUNK_CONFIG_PATH=str(work / "wt.toml"))
        if args.no_prewarm:
            self.env["VEPO_SLOT_PREWARM"] = "0"
        if args.execute and args.fixture == "rg":
            self.env.update(CARGO_HOME=os.getenv("CARGO_HOME", str(Path.home() / ".cargo")),
                            RUSTUP_HOME=os.getenv("RUSTUP_HOME", str(Path.home() / ".rustup")))
        (work / "wt.toml").touch()
        self.tuned = None

    def cmd(self, *args, root=None):
        start = CLOCK()
        p = subprocess.run(args, cwd=root or self.repo, env=self.env, capture_output=True, timeout=180)
        label = Path(args[0]).name
        if label in {"vepo", "git", "jj", "wt"}:
            label += " " + args[1]
            if args[1] in {"slot", "worktree", "workspace"}:
                label += " " + args[2]
        self.calls.append((label, (CLOCK()-start)*1000))
        if p.returncode:
            raise RuntimeError(f"{args[:4]} exited {p.returncode}: {p.stderr[-500:]!r}")
        return p.stdout

    def setup(self):
        self.cmd("git", "clone", "-q", "--local", "--no-checkout", self.args.source, self.repo, root=self.work)
        self.cmd("git", "checkout", "-qb", "seed", self.pin)
        self.base = self.cmd("git", "show", f"{self.pin}:{self.rel}")
        verify((self.repo / self.rel).read_bytes(), self.base)
        if self.method in ("retained", "recycled", "sparse"):
            self.tuned = TunedGit(self, self.repo)
            self.env = self.tuned.env
        if self.method == "jj":
            self.cmd("jj", "git", "init", "--colocate")
        if self.method in ("vepo", "live"):
            self.cmd(self.args.vepo, "init")

    def save_worker(self, task):
        worker = f"worker{task % 2}"
        self.cmd(self.args.vepo, "slot", "sync", worker)
        self.cmd(self.args.vepo, "fork", worker, f"task{task}", "--force")

    def close_slot(self, task):
        name = f"task{task}"
        if self.method == "live":
            self.save_worker(task)
            name = f"worker{task % 2}"
        self.cmd(self.args.vepo, "slot", "remove", name)
        self.active.pop(task % 2)

    def select(self, task):
        lane = task % 2
        name = f"task{task}"
        old = self.active.get(lane)
        if old == task:
            return self.paths[task]
        new = task not in self.expected
        if self.method == "live":
            worker = f"worker{lane}"
            if old is None:
                root = Path(self.cmd(self.args.vepo, "slot", "create", worker).decode().strip())
            else:
                root = self.paths[old]
                self.save_worker(old)
                if new:
                    self.cmd(self.args.vepo, "new", name)
                self.cmd(self.args.vepo, "fork", name, worker, "--force")
                self.cmd(self.args.vepo, "slot", "sync", worker)
        elif self.method == "vepo":
            if old is not None:
                self.close_slot(old)
            root = Path(self.cmd(self.args.vepo, "slot", "create", name).decode().strip())
        elif self.method == "wt":
            if new:
                self.cmd("wt", "switch", "--no-cd", "--no-hooks", "--yes", "--create", name)
                listing = self.cmd("git", "worktree", "list", "--porcelain").decode()
                root = next(Path(block.splitlines()[0][9:]) for block in listing.split("\n\n")
                            if f"branch refs/heads/{name}" in block.splitlines())
            else:
                root = self.paths[task]
        elif self.method == "jj":
            root = self.work / name
            if new:
                self.cmd("jj", "workspace", "add", root, "-r", self.pin)
        elif self.method == "retained":
            root = self.work / name
            if new:
                self.cmd("git", "worktree", "add", "-q", "-b", name, root, self.pin)
        else:
            root = (self.repo if lane == 0 and not self.args.preserve_primary
                    else self.work / f"worker-{lane}")
            if old is None and root != self.repo:
                self.cmd("git", "worktree", "add", "-q", "--detach", root, self.pin)
            if old is None and self.method == "sparse":
                self.cmd("git", "sparse-checkout", "set", "--cone", "--sparse-index",
                         self.rel.split("/")[0], root=root)
            if old is not None:
                self.checkpoint(root)
            args = ["-c", name, self.pin] if new else [name]
            self.cmd("git", "switch", "-q", *args, root=root)
        if self.work not in root.resolve().parents:
            raise RuntimeError("directory outside disposable HOME")
        self.paths[task] = root
        self.active[lane] = task
        return root

    def checkpoint(self, root):
        self.cmd("git", "add", "--", self.rel, root=root)
        self.cmd("git", "commit", "-qm", "park", root=root)

    def execute(self, root, tag, lane):
        # Two independent output locations for every method, including retained trees.
        target = self.work / f"build-{lane}"
        if self.args.fixture == "linux":
            self.cmd("cc", self.rel, "-o", target, root=root)
            result = self.cmd(target, root=root)
            verify(result.splitlines()[0], tag)
        elif self.args.fixture == "rg":
            self.cmd("cargo", "build", "--locked", "--offline", "--bin", "rg",
                     "--target-dir", target, root=root)
            p = subprocess.run([target / "debug/rg"], input=b"", cwd=root,
                               env=self.env, capture_output=True, timeout=20)
            if p.returncode != 2 or tag not in p.stderr:
                raise ValueError(f"stale or failed ripgrep build: {p.stderr[:200]!r}")
        else:
            # Run the tracked Vue shared module, with its real makeMap dependency.
            script = """
            const fs = require('node:fs'), ts = require('node:module').stripTypeScriptTypes
            const read = file => ts(fs.readFileSync('packages/shared/src/'+file+'.ts','utf8'))
            const body = read('makeMap') + '\\n' + read('general').replace(/^import .*$/m,'')
            const src = 'const __DEV__ = false;\\n' + body
            import('data:text/javascript;base64,'+Buffer.from(src).toString('base64')).then(m=>{
              if (m.camelize('hello-world') !== 'helloWorld') process.exit(1)
              process.stdout.write(m.workday)
            })
            """
            verify(self.cmd("node", "-e", script, root=root), tag)

    def visit(self, task, seq):
        for other in self.active.values():
            verify((self.paths[other] / self.rel).read_bytes(), self.expected[other])
        same = self.active.get(task % 2) == task
        self.calls.clear()
        start = CLOCK()
        root = self.select(task)
        selected = CLOCK()
        selection_calls = self.calls.copy()
        path = root / self.rel
        verify(path.read_bytes(), self.expected.get(task, self.base))
        if path.is_symlink() or path.stat().st_mode & 0o111:
            raise ValueError("unexpected tracked file type or mode")
        tag = f"task-{task}-revision-{seq}-end".encode()
        payload = self.base + b"\n// " + tag + b"\n"
        if self.args.execute:
            if self.args.fixture == "rg":
                payload = self.base.replace(b"ripgrep requires at least one pattern to execute a search", tag)
            elif self.args.fixture == "linux":
                payload = self.base.replace(b"/* this file is generated - do not edit */", tag)
            else:
                payload = self.base + b"\nexport const workday = '" + tag + b"'\n"
        path.write_bytes(payload)
        self.expected[task] = payload
        # A fresh process reads the source through the selected directory.
        verify(self.cmd("cat", self.rel, root=root), payload)
        if self.args.execute:
            self.execute(root, tag, task % 2)
        end = CLOCK()
        for other in self.active.values():
            verify((self.paths[other] / self.rel).read_bytes(), self.expected[other])
        return dict(task=task, same=same, select_ms=(selected-start)*1000,
                    selection_calls=selection_calls, ready_ms=(end-start)*1000)

    def audit(self):
        if self.method in ("vepo", "live"):
            for task in list(self.active.values()):
                self.close_slot(task)
        elif self.method in ("plain", "sparse", "recycled"):
            for task in self.active.values():
                self.checkpoint(self.paths[task])
        for task, payload in self.expected.items():
            if self.method in ("vepo", "live"):
                data = self.cmd(self.args.vepo, "read", f"task{task}", self.rel)
            elif self.method in ("plain", "sparse", "recycled"):
                data = self.cmd("git", "show", f"task{task}:{self.rel}")
            else:
                data = (self.paths[task] / self.rel).read_bytes()
            verify(data, payload)

    def run(self):
        prime, visits = schedule(self.n, self.args.visits)
        self.setup()
        baseline = used(self.work)
        watch = str(self.tuned.wm.sock) if self.tuned and self.tuned.wm else None
        sampler = Sampler(match=lambda pid, p: str(self.work) in p.cmd or
                          (watch is not None and watch in p.cmd)).start()
        try:
            start = CLOCK()
            first = [self.visit(task, i) for i, task in enumerate(prime)]
            setup_ms = (CLOCK()-start)*1000
            setup_bytes = used(self.work)-baseline
            if self.tuned:
                for path in set(self.paths.values()):
                    self.tuned.prepare(path)
                    self.tuned.verify(path)
            steps = []
            disk = []
            for i, task in enumerate(visits, self.n):
                steps.append(self.visit(task, i))
                disk.append(used(self.work)-baseline)
            metrics = sampler.finish(5)
            if self.tuned:
                for path in set(self.paths.values()):
                    self.tuned.verify(path)
            steady = used(self.work)-baseline
            start = CLOCK()
            self.audit()
            audit_ms = (CLOCK()-start)*1000
        finally:
            sampler.stop()
        times = sorted(s["ready_ms"] for s in steps)
        return dict(prime=first, steps=steps, setup_ms=setup_ms, audit_ms=audit_ms,
                    p50_ms=statistics.median(times), p95_ms=times[math.ceil(.95*len(times))-1],
                    monitor=self.tuned.kind if self.tuned else None, resources=metrics,
                    setup_bytes=setup_bytes, steady_bytes=steady, peak_sample_bytes=max(disk+[setup_bytes]),
                    directories=len(set(self.paths.values())))

    def close(self):
        if self.method in ("vepo", "live"):
            for task in list(self.active.values()):
                self.close_slot(task)
        for cleanup in reversed(self.cleanups):
            cleanup()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture", choices=PINS)
    p.add_argument("source", type=Path)
    p.add_argument("--vepo", type=Path, required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--tasks", type=int, nargs="+", default=[1, 2, 4, 16])
    p.add_argument("--visits", type=int, default=32)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--execute", action="store_true", help="also build/run a task-specific probe")
    p.add_argument("--no-prewarm", action="store_true", help="disable the Slot's search prewarm")
    p.add_argument("--preserve-primary", action="store_true",
                   help="give recycling Git lanes their own worktrees, keeping the primary checkout intact")
    p.add_argument("--methods", choices=METHODS, nargs="+", default=list(METHODS))
    args = p.parse_args()
    args.source = args.source.resolve()
    args.vepo = args.vepo.resolve()
    args.work = args.work.resolve()
    args.work.mkdir(parents=True, exist_ok=True)
    bench_guard.watch_disk(args.work)
    version = subprocess.check_output([args.vepo, "--version"], text=True).strip()
    if "clean)" not in version:
        raise ValueError("build vepo at a clean revision")
    meta = dict(vepo=version, binary=hashlib.sha256(args.vepo.read_bytes()).hexdigest(),
                script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), platform=platform.platform(),
                fixture=args.fixture, pin=PINS[args.fixture][0], execute=args.execute,
                prewarm=not args.no_prewarm, preserve_primary=args.preserve_primary, tier="explore", tools={})
    for tool in ("git", "jj", "wt"):
        if shutil.which(tool):
            meta["tools"][tool] = subprocess.check_output([tool, "--version"], text=True).strip()
    errors = 0
    with args.out.open("x") as out:
        for n in args.tasks:
            for i in range(args.rounds):
                order = args.methods[i % len(args.methods):] + args.methods[:i % len(args.methods)]
                for method in order:
                    row = dict(meta, n=n, method=method, iteration=i, start=utc(), load=os.getloadavg())
                    start = CLOCK()
                    try:
                        with tempfile.TemporaryDirectory(dir=args.work) as temp:
                            day = Day(args, Path(temp), method, n)
                            try:
                                result = day.run()
                            finally:
                                day.close()
                        row.update(result)
                    except Exception as exc:
                        errors += 1
                        row["failure"] = str(exc)
                    row.update(end=utc(), elapsed_s=CLOCK()-start, guard=bench_guard.record())
                    print(json.dumps(row), file=out, flush=True)
                    print(n, method, row.get("failure", round(row.get("p50_ms", 0), 2)), flush=True)
    return int(errors > 0)


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("workday_bench", main, own_load=2))
