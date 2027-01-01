#!/usr/bin/env python3
"""
Vepo vs. Pooled Git Worktrees — Multi-Agent End-to-End Workload Benchmark
=========================================================================

Simulates N concurrent coding-agent candidate tasks (default: 16) sharing a
small pool of K reusable execution environments (default: 4 slots/worktrees):
  - Includes same-file parallel edits (adjacent functions, imports, JSON config
    keys, config.toml keys) AND 2 deliberately failing candidates that must
    be rejected before landing.
  - Measures end-to-end wall-clock time, throughput (tasks/min), cleanly
    integrated candidates, merge conflicts / manual interventions required,
    and total disk footprint INCLUDING warm slot/worktree caches.

Usage:
  python3 scripts/agent_workload_bench.py
  python3 scripts/agent_workload_bench.py --candidates 16 --slots 4 --dep-files 500
  python3 scripts/agent_workload_bench.py --json
"""

from __future__ import annotations

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)


import argparse
import concurrent.futures
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
from queue_land import queue_then_land  # noqa: E402


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, check=check)


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("VEPO_")}
    env["HOME"] = str(home)
    env["GIT_AUTHOR_NAME"] = "bench"
    env["GIT_AUTHOR_EMAIL"] = "bench@example.com"
    env["GIT_COMMITTER_NAME"] = "bench"
    env["GIT_COMMITTER_EMAIL"] = "bench@example.com"
    return env


def resolve_vepo_bin(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    root = Path(__file__).resolve().parent.parent
    rel = root / "target" / "release" / "vepo"
    if rel.is_file():
        return rel
    found = shutil.which("vepo")
    if found:
        return Path(found).resolve()
    raise SystemExit("vepo binary not found; build with `cargo build --release -p vepo-cli`")


def dir_size_kb(path: Path) -> int:
    if not path.exists():
        return 0
    r = subprocess.run(["du", "-sk", str(path)], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return 0
    return int(r.stdout.split()[0])


def cow_copy_cmd(src: Path, dst: Path) -> list[str]:
    if platform.system() == "Darwin":
        return ["cp", "-cR", str(src), str(dst)]
    return ["cp", "-R", "--reflink=auto", str(src), str(dst)]


def create_fixture_repo(repo: Path, dep_files: int, env: dict[str, str]) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-q", "-b", "main"], repo, env)
    (repo / ".gitignore").write_text("node_modules/\n")
    (repo / "src").mkdir()
    (repo / "src" / "math.ts").write_text(
        "export function add(a: number, b: number) { return a + b; }\n"
        "export function sub(a: number, b: number) { return a - b; }\n"
        "export function mul(a: number, b: number) { return a * b; }\n"
        "export function div(a: number, b: number) { return a / b; }\n"
    )
    (repo / "src" / "imports.ts").write_text("import { a } from './lib';\nexport const x = a;\n")
    (repo / "package.json").write_text(
        '{\n  "name": "agent-bench",\n  "version": "1.0.0",\n  "scripts": {\n    "test": "sh test.sh"\n  }\n}\n'
    )
    (repo / "settings.json").write_text(
        '{\n  "name": "agent-bench",\n  "tasks": {\n    "test": "sh test.sh"\n  }\n}\n'
    )
    (repo / "config.toml").write_text("[features]\nalpha=false\nbeta=false\ngamma=false\ndelta=false\n")
    for i in range(12):
        (repo / "src" / f"mod_{i}.ts").write_text(f"export function fn_{i}() {{ return {i}; }}\n")
    (repo / "test.sh").write_text(
        "#!/bin/sh\n"
        "set -e\n"
        "test -d node_modules\n"
        "! grep -q 'BROKEN_CANDIDATE' src/*.ts\n"
    )
    os.chmod(repo / "test.sh", 0o755)

    nm = repo / "node_modules" / "pkg"
    nm.mkdir(parents=True)
    payload = "// dependency payload\n" * 40
    for i in range(dep_files):
        (nm / f"dep_{i}.js").write_text(payload)

    run(["git", "add", "."], repo, env)
    run(["git", "commit", "-q", "-m", "base"], repo, env)


def build_tasks(n_candidates: int) -> list[dict]:
    """Build deterministic multi-agent tasks including same-file parallel edits and 2 failing tasks."""
    tasks = [
        # Pair 1: adjacent functions in src/math.ts (git conflicts, vepo commutes)
        {"id": "cand-00", "kind": "replace", "file": "src/math.ts", "old": "return a + b;", "new": "return (a + b) | 0;"},
        {"id": "cand-01", "kind": "replace", "file": "src/math.ts", "old": "return a - b;", "new": "return (a - b) | 0;"},
        # Pair 2: same import line in src/imports.ts (git conflicts, vepo commutes)
        {"id": "cand-02", "kind": "replace", "file": "src/imports.ts", "old": "{ a }", "new": "{ a, b }", "verify": ", b"},
        {"id": "cand-03", "kind": "replace", "file": "src/imports.ts", "old": "{ a }", "new": "{ a, c }", "verify": ", c"},
        # Pair 3: JSON object keys in settings.json (git conflicts, vepo commutes)
        {"id": "cand-04", "kind": "replace", "file": "settings.json", "old": '"test": "sh test.sh"', "new": '"test": "sh test.sh",\n    "lint": "true"', "verify": '"lint": "true"'},
        {"id": "cand-05", "kind": "replace", "file": "settings.json", "old": '"test": "sh test.sh"', "new": '"test": "sh test.sh",\n    "bench": "true"', "verify": '"bench": "true"'},
        # Pair 4: adjacent keys in config.toml (git conflicts, vepo commutes)
        {"id": "cand-06", "kind": "replace", "file": "config.toml", "old": "alpha=false", "new": "alpha=true"},
        {"id": "cand-07", "kind": "replace", "file": "config.toml", "old": "beta=false", "new": "beta=true"},
        # Two deliberately failing candidates (must be filtered out before landing!)
        {"id": "cand-08", "kind": "append", "file": "src/mod_0.ts", "text": "\n// BROKEN_CANDIDATE\n", "should_fail": True},
        {"id": "cand-09", "kind": "append", "file": "src/mod_1.ts", "text": "\n// BROKEN_CANDIDATE\n", "should_fail": True},
    ]
    idx = len(tasks)
    while len(tasks) < n_candidates:
        m = (idx - 8) % 10 + 2
        tasks.append({
            "id": f"cand-{idx:02d}",
            "kind": "append",
            "file": f"src/mod_{m}.ts",
            "text": f"\nexport function extra_{idx}() {{ return {idx}; }}\n",
        })
        idx += 1
    return tasks[:n_candidates]


def task_cmd_argv(task: dict) -> list[str]:
    """Build a shell-free argv for applying the task edit + running test.sh.
    Asserts the replacement target actually matched so silent no-ops are impossible."""
    if task["kind"] == "replace":
        code = (
            "import sys, subprocess; from pathlib import Path; "
            "p = Path(sys.argv[1]); s = p.read_text(); "
            "assert sys.argv[2] in s, f'target not found in {p}'; "
            "p.write_text(s.replace(sys.argv[2], sys.argv[3], 1)); "
            "sys.exit(subprocess.call(['sh', 'test.sh']))"
        )
        return ["python3", "-c", code, task["file"], task["old"], task["new"]]
    else:
        code = (
            "import sys, subprocess; from pathlib import Path; "
            "p = Path(sys.argv[1]); p.write_text(p.read_text() + sys.argv[2]); "
            "sys.exit(subprocess.call(['sh', 'test.sh']))"
        )
        return ["python3", "-c", code, task["file"], task["text"]]


def verify_landed_tree(repo: Path, tasks: list[dict]) -> tuple[int, int, int]:
    """Inspect the final landed files on disk and count (intended_present, intended_total, bad_markers_found)."""
    intended_present = 0
    intended_total = 0
    bad_markers = 0
    for t in tasks:
        text = (repo / t["file"]).read_text()
        if t.get("should_fail"):
            if "BROKEN_CANDIDATE" in text:
                bad_markers += 1
        else:
            intended_total += 1
            needle = t.get("verify") or (t["new"] if t["kind"] == "replace" else t["text"].strip())
            if needle in text:
                intended_present += 1
    return intended_present, intended_total, bad_markers


def bench_vepo_workload(vepo_bin: Path, base_repo: Path, tasks: list[dict], slots: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="vepo-agent-wl-") as td:
        root = Path(td)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo)

        t0 = time.perf_counter()
        run([str(vepo_bin), "init"], repo, env)
        for t in tasks:
            run([str(vepo_bin), "new", t["id"]], repo, env)

        # Execute all N candidate tasks concurrently across the K-slot warm pool
        def worker(task: dict) -> tuple[str, bool, bool]:
            res = run([str(vepo_bin), "run", task["id"], "--", *task_cmd_argv(task)], repo, env, check=False)
            return (task["id"], res.returncode == 0, bool(task.get("should_fail")))

        with concurrent.futures.ThreadPoolExecutor(max_workers=slots) as ex:
            outcomes = list(ex.map(worker, tasks))
        for tid, ok, should_fail in outcomes:
            if not should_fail and not ok:
                raise RuntimeError(f"vepo valid worker {tid} unexpectedly failed")

        # Queue-check all candidates in one speculative batch, then compose and land the accepted
        # ones. (`vepo queue --land` is unavailable, see queue_land.py.)
        cand_ids = [t["id"] for t in tasks]
        ql = queue_then_land(vepo_bin, cand_ids, ["sh", "test.sh"], repo, env, include_new=True)
        wall_ms = (time.perf_counter() - t0) * 1000.0
        if ql.rc != 0 or (ql.accepted and not ql.landed_oid):
            raise RuntimeError(f"vepo queue + land failed at {ql.stage} (rc={ql.rc}): {ql.stderr[-800:]}")

        accepted = ql.accepted
        rejected = ql.report.get("solo_failed", [])
        conflicts = len(ql.report.get("incompatible", []))

        present, total_valid, bad_markers = verify_landed_tree(repo, tasks)
        if bad_markers != 0:
            raise RuntimeError(f"vepo landed {bad_markers} bad markers!")

        # Total disk INCLUDING warm slot cache under HOME/.cache/vepo
        disk_repo_kb = dir_size_kb(repo / ".vepo")
        disk_cache_kb = dir_size_kb(home / ".cache" / "vepo") + dir_size_kb(home / ".vepo")
        return {
            "backend": "vepo",
            "candidates": len(tasks),
            "slots": slots,
            "wall_ms": round(wall_ms, 1),
            "tasks_per_min": round(len(tasks) / (wall_ms / 60000.0), 1),
            "accepted": len(accepted),
            "verified_present": present,
            "valid_total": total_valid,
            "solo_failed_filtered": len(rejected),
            "merge_conflicts_or_interventions": conflicts,
            "disk_vepo_kb": disk_repo_kb,
            "disk_warm_cache_kb": disk_cache_kb,
            "disk_total_kb": disk_repo_kb + disk_cache_kb,
        }


def bench_pooled_worktree_workload(base_repo: Path, tasks: list[dict], slots: int) -> dict:
    with tempfile.TemporaryDirectory(prefix="git-pool-wl-") as td:
        root = Path(td)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo)

        t0 = time.perf_counter()
        # Setup K pre-pooled reusable worktrees with CoW node_modules
        wt_pool: list[Path] = []
        for i in range(slots):
            wt = root / f"wt-{i}"
            run(["git", "worktree", "add", "--detach", str(wt)], repo, env)
            r_cp = run(cow_copy_cmd(repo / "node_modules", wt / "node_modules"), repo, env, check=False)
            if r_cp.returncode != 0:
                shutil.copytree(repo / "node_modules", wt / "node_modules")
            wt_pool.append(wt)

        base_sha = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()

        # Assign tasks round-robin across the K worktrees (with per-worktree serialization)
        import queue
        pool_q: queue.Queue[Path] = queue.Queue()
        for wt in wt_pool:
            pool_q.put(wt)

        def worker(task: dict) -> tuple[str, str | None]:
            wt = pool_q.get()
            try:
                run(["git", "checkout", "-q", "--detach", base_sha], wt, env)
                run(["git", "reset", "-q", "--hard", base_sha], wt, env)
                res = run(task_cmd_argv(task), wt, env, check=False)
                if res.returncode != 0:
                    run(["git", "reset", "-q", "--hard", base_sha], wt, env)
                    return (task["id"], None)
                run(["git", "add", "-A"], wt, env)
                run(["git", "commit", "-q", "-m", task["id"]], wt, env)
                sha = run(["git", "rev-parse", "HEAD"], wt, env).stdout.strip()
                return (task["id"], sha)
            finally:
                pool_q.put(wt)

        with concurrent.futures.ThreadPoolExecutor(max_workers=slots) as ex:
            results = list(ex.map(worker, tasks))

        # Sequential integration onto main + re-verify after each merge
        accepted = 0
        rejected = 0
        conflicts = 0
        for tid, sha in results:
            if sha is None:
                rejected += 1
                continue
            m_res = run(["git", "merge", "--no-edit", sha], repo, env, check=False)
            if m_res.returncode != 0:
                run(["git", "merge", "--abort"], repo, env, check=False)
                conflicts += 1
                continue
            v_res = run(["sh", "test.sh"], repo, env, check=False)
            if v_res.returncode != 0:
                run(["git", "reset", "-q", "--hard", "HEAD~1"], repo, env)
                rejected += 1
            else:
                accepted += 1

        wall_ms = (time.perf_counter() - t0) * 1000.0
        present, total_valid, bad_markers = verify_landed_tree(repo, tasks)
        if bad_markers != 0:
            raise RuntimeError(f"pooled-git landed {bad_markers} bad markers!")
        disk_total_kb = sum(dir_size_kb(wt) for wt in wt_pool)
        return {
            "backend": "pooled-git-worktrees",
            "candidates": len(tasks),
            "slots": slots,
            "wall_ms": round(wall_ms, 1),
            "tasks_per_min": round(len(tasks) / (wall_ms / 60000.0), 1),
            "accepted": accepted,
            "verified_present": present,
            "valid_total": total_valid,
            "solo_failed_filtered": rejected,
            "merge_conflicts_or_interventions": conflicts,
            "disk_total_kb": disk_total_kb,
        }


def main() -> int:
    ap = argparse.ArgumentParser(description="Multi-agent workload benchmark: Vepo vs Pooled Git Worktrees")
    ap.add_argument("--vepo", default=None, help="Path to vepo binary")
    ap.add_argument("--candidates", type=int, default=16, help="Number of concurrent candidate tasks")
    ap.add_argument("--slots", type=int, default=4, help="Number of reusable execution slots/worktrees")
    ap.add_argument("--dep-files", type=int, default=500, help="Files in node_modules")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    vepo_bin = resolve_vepo_bin(args.vepo)
    tasks = build_tasks(args.candidates)

    with tempfile.TemporaryDirectory(prefix="vepo-wl-base-") as td:
        root = Path(td)
        home = root / "home"
        home.mkdir()
        base_repo = root / "base"
        create_fixture_repo(base_repo, args.dep_files, clean_env(home))

        v = bench_vepo_workload(vepo_bin, base_repo, tasks, args.slots)
        g = bench_pooled_worktree_workload(base_repo, tasks, args.slots)

    if args.json:
        print(json.dumps({"vepo": v, "pooled_git": g, "load": bench_guard.record()}, indent=2))
    else:
        print(f"=== Multi-Agent Workload Benchmark ({args.candidates} candidates, {args.slots} warm slots, {args.dep_files} dep files) ===")
        print(f"{'Metric':38s} | {'Vepo':>14s} | {'Pooled Git':>14s}")
        print("-" * 72)
        print(f"{'Total wall-clock time':38s} | {v['wall_ms']:11.1f} ms | {g['wall_ms']:11.1f} ms")
        print(f"{'Throughput (tasks/min)':38s} | {v['tasks_per_min']:14.1f} | {g['tasks_per_min']:14.1f}")
        print(f"{'Cleanly integrated (verified in tree)':38s} | {v['verified_present']:11d}/{v['valid_total']:<2d} | {g['verified_present']:11d}/{g['valid_total']:<2d}")
        print(f"{'Failing candidates auto-filtered':38s} | {v['solo_failed_filtered']:14d} | {g['solo_failed_filtered']:14d}")
        print(f"{'Merge conflicts / manual retries':38s} | {v['merge_conflicts_or_interventions']:14d} | {g['merge_conflicts_or_interventions']:14d}")
        print(f"{'Total disk (incl. warm caches)':38s} | {v['disk_total_kb']:11d} KB | {g['disk_total_kb']:11d} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("agent_workload_bench", main, own_load=4))
