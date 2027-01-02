#!/usr/bin/env python3
"""
Vepo vs. Pooled Git — Multi-Agent End-to-End Workload Benchmark
=========================================================================

Simulates N coding-agent candidate tasks (default: 16) with at most K concurrent
workers (default: 4). Git provisions K checkouts. Vepo allocates Slots on demand.
The worker limit does not measure Slot reuse. With --direct-variants, Vepo
authors all edits in one guarded fork and the queue handles admission.
K also caps the Vepo queue workers in every mode.
  - Includes same-file parallel edits (adjacent functions, imports, JSON config
    keys, config.toml keys) AND 2 deliberately failing candidates that must
    be rejected before landing.
  - Report attempts and independently checked integrations separately.
    A partial result does not establish an equal-output speedup. The check
    happens after publication in a disposable fixture.
  - Process CPU includes waited-for children. Disk use is a post-run du
    estimate, including the owner and pool. It cannot identify shared extents
    or establish physical candidate savings.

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
import hashlib
import json
import os
import platform
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
from agent_workload_verify import verify_result
from queue_land import queue_then_land  # noqa: E402


def run(cmd: list[str], cwd: Path, env: dict[str, str] | None = None, check: bool = True,
        *, data: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, check=check,
                          input=data)


def clean_env(home: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VEPO_", "GIT_"))}
    env["HOME"] = str(home)
    env["VEPO_DATA_DIR"] = str(home / "events")
    env["VEPO_SKELETON_DIR"] = str(home / "pool")
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["VEPO_NO_SHIM"] = "1"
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
    r.check_returncode()
    return int(r.stdout.split()[0])


def cow_copy_cmd(src: Path, dst: Path) -> list[str]:
    if platform.system() == "Darwin":
        return ["cp", "-cR", str(src), str(dst)]
    return ["cp", "-R", "--reflink=auto", str(src), str(dst)]


def create_fixture_repo(repo: Path, dep_files: int, env: dict[str, str], modules: int = 12) -> None:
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
    for i in range(modules):
        (repo / "src" / f"mod_{i}.ts").write_text(f"export function fn_{i}() {{ return {i}; }}\n")
    (repo / "test.sh").write_text(
        "#!/bin/sh\n"
        "set -e\n"
        "test -d node_modules\n"
        "if grep -q 'BROKEN_CANDIDATE' src/*.ts; then exit 23; else test $? -eq 1; fi\n"
    )
    os.chmod(repo / "test.sh", 0o755)

    nm = repo / "node_modules" / "pkg"
    nm.mkdir(parents=True)
    payload = "// dependency payload\n" * 40
    for i in range(dep_files):
        (nm / f"dep_{i}.js").write_text(payload)

    run(["git", "add", "."], repo, env)
    # Every backend copies this fixture immediately. Keep Git from starting
    # background maintenance that can remove objects/maintenance.lock mid-copy.
    # Scope this to setup so measured commits retain their normal settings.
    run(["git", "-c", "maintenance.auto=false", "commit", "-q", "-m", "base"], repo, env)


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


def disjoint_tasks(count: int) -> list[dict]:
    """Same candidate count and solo failures, with a distinct module for each edit."""
    return [
        {
            "id": f"cand-{i:02d}", "kind": "append", "file": f"src/mod_{i}.ts",
            "should_fail": i in (8, 9),
            "text": ("\n// BROKEN_CANDIDATE\n" if i in (8, 9) else
                     f"\nexport function extra_{i}() {{ return {i}; }}\n"),
        }
        for i in range(count)
    ]


def task_cmd_argv(task: dict) -> list[str]:
    """Build a shell-free argv for applying the task edit + running test.sh.
    Asserts the replacement target actually matched so silent no-ops are impossible."""
    if task["kind"] == "replace":
        code = (
            "import sys, subprocess; from pathlib import Path; "
            "p = Path(sys.argv[1]); s = p.read_text(); "
            "s.count(sys.argv[2]) == 1 or sys.exit('missing or ambiguous edit target'); "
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


def cpu_seconds() -> float:
    return sum(r.ru_utime + r.ru_stime for r in (
        resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    ))


def solo_passed(task: dict, result: subprocess.CompletedProcess) -> bool:
    expected = 23 if task.get("should_fail") else 0
    if result.returncode != expected:
        raise RuntimeError(
            f"{task['id']}: expected worker exit {expected}, got {result.returncode}: {result.stderr[-500:]}"
        )
    return expected == 0


def score(backend, root, repo, env, base, tasks, slots, accepted, rejected, conflicts, start):
    expected_failures = {t["id"] for t in tasks if t.get("should_fail")}
    if len(rejected) != len(expected_failures) or set(rejected) != expected_failures:
        raise RuntimeError(f"unexpected solo failures: {rejected}")
    all_ids = [t["id"] for t in tasks]
    if sorted(accepted + rejected + conflicts) != sorted(all_ids):
        raise RuntimeError("outcomes do not partition the candidate set")
    run(["sh", "test.sh"], repo, env)
    head = verify_result(repo, base, tasks, accepted, env)
    elapsed = time.perf_counter() - start[0]
    cpu = cpu_seconds() - start[1]
    valid = len(tasks) - len(expected_failures)
    return {
        "backend": backend, "candidates": len(tasks), "slots": slots,
        "wall_ms": round(elapsed * 1000, 1), "cpu_ms": round(cpu * 1000, 1),
        "attempts_per_min": round(len(tasks) * 60 / elapsed, 1),
        "verified_per_min": round(len(accepted) * 60 / elapsed, 1),
        "verified_per_cpu_second": len(accepted) / cpu if cpu > 0 else None,
        "accepted": len(accepted), "accepted_ids": accepted, "conflict_ids": conflicts,
        "solo_failed_ids": rejected, "solo_failed_filtered": len(rejected),
        "verified_present": len(accepted), "valid_total": valid,
        "complete": len(accepted) == valid, "base": base, "head": head,
        "merge_conflicts_or_interventions": len(conflicts),
        "post_run_du_kb": dir_size_kb(root),
        "publication_verified": False,
    }


def create_candidates(vepo_bin: Path, repo: Path, env: dict[str, str], names: list[str], batch_fork: bool) -> None:
    for name in names[:1] if batch_fork else names:
        run([str(vepo_bin), "new", name], repo, env)
    if not batch_fork or len(names) < 2:
        return

    seed, *targets = names
    log = run([str(vepo_bin), "op", "log", "--ref", seed, "-l", "1", "--json"], repo, env)
    entry, = json.loads(log.stdout)
    revision = entry["new_delta_id"]
    if entry["ref_name"] != seed or not re.fullmatch(r"[0-9a-f]{64}", revision):
        raise RuntimeError("invalid seed revision for batch fork")
    result = run([str(vepo_bin), "fork", seed, *targets, "--expected-delta-id", revision, "--json"], repo, env)
    receipt = json.loads(result.stdout)
    if receipt["from"] != seed or receipt["names"] != targets or receipt["delta_id"] != revision:
        raise RuntimeError("batch fork receipt does not match requested candidates")


def create_direct_variants(vepo_bin: Path, repo: Path, env: dict[str, str], base_sha: str,
                           tasks: list[dict]) -> dict[str, str]:
    """Create real candidate refs in one transaction from a separate immutable input."""
    seed = "variant-seed"
    vepo = str(vepo_bin)
    created = json.loads(run([vepo, "new", seed, "--base", base_sha, "--json"], repo, env).stdout)
    revision = created["delta_id"]
    if (created["name"] != seed or created["base_oid"] != base_sha
            or not re.fullmatch(r"[0-9a-f]{64}", revision)):
        raise RuntimeError("invalid direct variant seed receipt")

    # Append to the pinned file, never the mutable checkout. Authenticate each
    # base digest again at edit time. Replacements already require one match.
    paths = list(dict.fromkeys(t["file"] for t in tasks if t["kind"] == "append"))
    sources = {}
    for offset in range(0, len(paths), 4096):
        chunk = paths[offset:offset + 4096]
        result = run([vepo, "read-batch", "--delta", revision, *chunk], repo, env)
        batch = json.loads(result.stdout)
        row, = batch["revisions"]
        if batch["paths"] != chunk or row["delta_id"] != revision or len(row["files"]) != len(chunk):
            raise RuntimeError("unexpected direct variant input")
        for path, file in zip(chunk, row["files"]):
            digest = file["digest"]
            sources[path] = (digest, batch["blobs"][digest])

    plan = []
    for task in tasks:
        path = task["file"]
        if task["kind"] == "append":
            digest, text = sources[path]
            edit = {"path": path, "expected_digest": digest, "content": text + task["text"]}
        elif task["kind"] == "replace":
            edit = {"path": path, "replace": task["old"], "with": task["new"]}
        else:
            raise ValueError(f"unknown task kind: {task['kind']}")
        plan.append({"name": task["id"], "edits": [edit]})

    result = run([vepo, "fork", seed, "--expected-delta-id", revision, "--variants", "-", "--json"],
                 repo, env, data=json.dumps(plan))
    receipt = json.loads(result.stdout)
    variants = receipt["variants"]
    names = [t["id"] for t in tasks]
    pins = {item["name"]: item["delta_id"] for item in variants}
    if (receipt["from"] != seed or receipt["delta_id"] != revision
            or [item["name"] for item in variants] != names or len(pins) != len(names)
            or len(set(pins.values()) | {revision}) != len(names) + 1
            or any(not re.fullmatch(r"[0-9a-f]{64}", pin) for pin in pins.values())):
        raise RuntimeError("direct variant fork receipt does not match requested candidates")
    return pins


def bench_vepo_workload(vepo_bin: Path, base_repo: Path, tasks: list[dict], slots: int,
                        recheck_failures: bool = False, batch_fork: bool = False,
                        direct_variants: bool = False) -> dict:
    if direct_variants and (batch_fork or recheck_failures):
        raise ValueError("direct variants cannot use batch fork or recheck failures")
    with tempfile.TemporaryDirectory(prefix="vepo-agent-wl-") as td:
        root = Path(td)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo)

        base_sha = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
        start = (time.perf_counter(), cpu_seconds())
        run([str(vepo_bin), "init"], repo, env)
        pins = None
        if direct_variants:
            pins = create_direct_variants(vepo_bin, repo, env, base_sha, tasks)
            cand_ids = list(pins)
            rejected = []
        else:
            create_candidates(vepo_bin, repo, env, [t["id"] for t in tasks], batch_fork)

            # Limit concurrent commands. Vepo manages its own Slot pool.
            def worker(task: dict) -> bool:
                res = run([str(vepo_bin), "run", task["id"], "--", *task_cmd_argv(task)], repo, env, check=False)
                return solo_passed(task, res)

            with concurrent.futures.ThreadPoolExecutor(max_workers=slots) as ex:
                passed = list(ex.map(worker, tasks))

            # Match the Git worker policy. Keep the full queue as a separate
            # diagnostic of the cost of rediscovering known failures.
            rejected = [t["id"] for t, ok in zip(tasks, passed) if not ok]
            cand_ids = [t["id"] for t, ok in zip(tasks, passed) if ok or recheck_failures]
        if not cand_ids:
            return score("vepo", root, repo, env, base_sha, tasks, slots, [], rejected, [], start)
        # Ordinary workers remove known failures before the queue unless
        # rechecking. Direct variants send every task to the queue.
        queued = set(cand_ids)
        expected_exits = {t["id"]: 23 for t in tasks if t.get("should_fail") and t["id"] in queued}
        ql = queue_then_land(vepo_bin, cand_ids, ["sh", "test.sh"], repo, env,
                             include_new=True, jobs=slots, expected_pins=pins,
                             expected_solo_exits=expected_exits)
        if ql.rc != 0 or (ql.accepted and not ql.landed_oid):
            raise RuntimeError(f"vepo queue + land failed at {ql.stage} (rc={ql.rc}): {ql.stderr[-800:]}")

        solo_failed = ql.report["solo_failed"]
        if pins is not None:
            if ql.accepted_delta_ids != [pins[name] for name in ql.accepted]:
                raise RuntimeError("queue accepted different direct variant revisions")
            rejected = solo_failed
        elif sorted(solo_failed) != (sorted(rejected) if recheck_failures else []):
            raise RuntimeError(f"inconsistent worker and queue outcomes: {solo_failed}")
        if any(ql.report["solo_failures"][name]["exit_code"] != 23 for name in solo_failed):
            raise RuntimeError("queue rejected a candidate for an unexpected reason")
        conflicts = [item["delta"] for item in ql.report["incompatible"]]
        report = score("vepo", root, repo, env, base_sha, tasks, slots, ql.accepted, rejected, conflicts, start)
        if (ql.landed_oid or base_sha) != report["head"]:
            raise RuntimeError("checkout differs from queue landing receipt")
        return report


def integrate_git_batch(repo: Path, env: dict[str, str], pins: list[str]) -> None:
    """Apply passing disjoint edits together. Any failure invalidates the trial."""
    if pins:
        run(["git", "cherry-pick", "--no-commit", *pins], repo, env)
        run(["sh", "test.sh"], repo, env)
        run(["git", "commit", "-q", "-m", "Integrate passing candidates"], repo, env)


def bench_pooled_worktree_workload(base_repo: Path, tasks: list[dict], slots: int,
                                   pool="worktrees", integration="sequential", inprocess=False) -> dict:
    if inprocess and (pool != "shared-clones" or integration != "batch" or slots < 1
                      or not tasks or tasks != disjoint_tasks(len(tasks))):
        raise ValueError("--git-inprocess requires shared-clones, batch, positive slots and disjoint tasks")
    with tempfile.TemporaryDirectory(prefix="git-pool-wl-") as td:
        root = Path(td)
        home = root / "home"
        repo = root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo)

        base_sha = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
        start = (time.perf_counter(), cpu_seconds())

        def provision(i: int) -> Path:
            wt = root / f"wt-{i}"
            if pool == "shared-clones":
                run(["git", "clone", "--shared", "-q", str(repo), str(wt)], root, env)
            else:
                run(["git", "worktree", "add", "--detach", str(wt)], repo, env)
            r_cp = run(cow_copy_cmd(repo / "node_modules", wt / "node_modules"), repo, env, check=False)
            if r_cp.returncode != 0:
                # A failed CoW copy may have already created a partial directory.
                if (wt / "node_modules").exists():
                    shutil.rmtree(wt / "node_modules")
                shutil.copytree(repo / "node_modules", wt / "node_modules")
            return wt

        worker_env = env.copy()
        if pool == "shared-clones":
            # Each checkout has its own index and refs. New objects must be
            # visible to the integration repository as well as to workers.
            worker_env["GIT_OBJECT_DIRECTORY"] = str(repo / ".git" / "objects")

        # A worker leases one available checkout for the duration of its task.
        import queue
        pool_q: queue.Queue[Path] = queue.Queue()

        def worker(task: dict) -> tuple[str, str | None]:
            wt = pool_q.get()
            try:
                run(["git", "checkout", "-q", "-f", "--detach", base_sha], wt, worker_env)
                if inprocess:
                    path = wt / task["file"]
                    path.write_text(path.read_text() + task["text"])
                    cmd = ["sh", "test.sh"]
                else:
                    cmd = task_cmd_argv(task)
                res = run(cmd, wt, worker_env, check=False)
                if not solo_passed(task, res):
                    # Every in-process edit is tracked and the next checkout discards it.
                    if not inprocess:
                        run(["git", "reset", "-q", "--hard", base_sha], wt, worker_env)
                    return (task["id"], None)
                if inprocess:
                    run(["git", "commit", "-q", "-a", "-m", task["id"]], wt, worker_env)
                else:
                    run(["git", "add", "-A"], wt, worker_env)
                    run(["git", "commit", "-q", "-m", task["id"]], wt, worker_env)
                sha = run(["git", "rev-parse", "HEAD"], wt, worker_env).stdout.strip()
                return (task["id"], sha)
            finally:
                pool_q.put(wt)

        with concurrent.futures.ThreadPoolExecutor(max_workers=slots) as ex:
            checkouts = ex.map(provision, range(slots)) if inprocess else map(provision, range(slots))
            for wt in checkouts:
                pool_q.put(wt)
            results = list(ex.map(worker, tasks))

        if integration == "batch":
            pins = [sha for _, sha in results if sha is not None]
            integrate_git_batch(repo, env, pins)
            accepted = [tid for tid, sha in results if sha is not None]
            rejected = [tid for tid, sha in results if sha is None]
            backend = f"pooled-git-{pool}" + ("-inprocess" if inprocess else "")
            return score(backend, root, repo, env, base_sha, tasks, slots,
                         accepted, rejected, [], start)
        if integration != "sequential":
            raise ValueError(f"unknown Git integration mode: {integration}")

        # Sequential integration onto main + re-verify after each merge
        accepted, rejected, conflicts = [], [], []
        for tid, sha in results:
            if sha is None:
                rejected.append(tid)
                continue
            before = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
            merge = run(["git", "merge", "--no-edit", sha], repo, env, check=False)
            if merge.returncode:
                if not run(["git", "ls-files", "-u"], repo, env).stdout:
                    raise RuntimeError(f"merge failure for {tid}: {merge.stderr}")
                run(["git", "merge", "--abort"], repo, env)
                conflicts.append(tid)
                continue
            checked = run(["sh", "test.sh"], repo, env, check=False)
            if checked.returncode:
                run(["git", "reset", "-q", "--hard", before], repo, env)
                raise RuntimeError(f"unexpected integrated test failure for {tid}")
            accepted.append(tid)
        return score(f"pooled-git-{pool}", root, repo, env, base_sha, tasks, slots,
                     accepted, rejected, conflicts, start)


def main() -> int:
    ap = argparse.ArgumentParser(description="Multi-agent workload benchmark: Vepo vs Pooled Git Worktrees")
    ap.add_argument("--vepo", default=None, help="Path to vepo binary")
    ap.add_argument("--candidates", type=int, default=16, help="Total candidate tasks")
    ap.add_argument("--slots", type=int, default=4, help="Maximum concurrent workers and size of the Git checkout pool")
    ap.add_argument("--dep-files", type=int, default=500, help="Files in node_modules")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--git-pool", choices=("worktrees", "shared-clones"), default="worktrees")
    ap.add_argument("--git-integration", choices=("sequential", "batch"), default="sequential",
                    help="Test after each merge or test disjoint changes together before committing")
    ap.add_argument("--workload", choices=("mixed", "disjoint"), default="mixed")
    ap.add_argument("--git-inprocess", action="store_true",
                    help="Provision shared clones concurrently and apply disjoint batch edits in Python workers")
    ap.add_argument("--git-first", action="store_true", help="Reverse arm order for paired trials")
    setup = ap.add_mutually_exclusive_group()
    setup.add_argument("--direct-variants", action="store_true",
                       help="Fork all edits at once and let the queue perform the solo checks")
    setup.add_argument("--batch-fork", action="store_true",
                       help="Create one Vepo candidate and fork all other names from its pinned revision")
    ap.add_argument("--recheck-failures", action="store_true",
                    help="Send known failed workers to Vepo queue as an extra diagnostic")
    args = ap.parse_args()
    if args.direct_variants and args.recheck_failures:
        ap.error("--direct-variants cannot be used with --recheck-failures")
    if args.git_inprocess and (args.workload, args.git_pool, args.git_integration) != ("disjoint", "shared-clones", "batch"):
        ap.error("--git-inprocess requires --workload disjoint --git-pool shared-clones --git-integration batch")
    if args.git_integration == "batch" and args.workload != "disjoint":
        ap.error("--git-integration batch requires --workload disjoint")
    if min(args.candidates, args.slots, args.dep_files) < 1:
        ap.error("candidates, slots and dep-files must be positive")

    vepo_bin = resolve_vepo_bin(args.vepo)
    tasks = (build_tasks if args.workload == "mixed" else disjoint_tasks)(args.candidates)

    with tempfile.TemporaryDirectory(prefix="vepo-wl-base-") as td:
        root = Path(td)
        home = root / "home"
        home.mkdir()
        base_repo = root / "base"
        modules = args.candidates if args.workload == "disjoint" else 12
        create_fixture_repo(base_repo, args.dep_files, clean_env(home), modules)

        if args.git_first:
            g = bench_pooled_worktree_workload(base_repo, tasks, args.slots, args.git_pool, args.git_integration,
                                               inprocess=args.git_inprocess)
        v = bench_vepo_workload(vepo_bin, base_repo, tasks, args.slots, args.recheck_failures,
                                args.batch_fork, args.direct_variants)
        if not args.git_first:
            g = bench_pooled_worktree_workload(base_repo, tasks, args.slots, args.git_pool, args.git_integration,
                                               inprocess=args.git_inprocess)

    if args.json:
        print(json.dumps({
            "git_integration": args.git_integration, "git_inprocess": args.git_inprocess,
            "batch_fork": args.batch_fork,
            "direct_variants": args.direct_variants,
            "recheck_failures": args.recheck_failures, "workload": args.workload, "git_first": args.git_first,
            "vepo_version": subprocess.check_output([vepo_bin, "--version"], text=True).strip(),
            "vepo_sha256": hashlib.sha256(vepo_bin.read_bytes()).hexdigest(),
            "git_version": subprocess.check_output(["git", "--version"], text=True).strip(),
            "platform": platform.platform(), "dep_files": args.dep_files,
            "vepo": v, "pooled_git": g, "both_complete": v["complete"] and g["complete"],
            "load": bench_guard.record(),
        }, indent=2))
    else:
        if args.git_inprocess:
            print(f"Git backend: {g['backend']}")
        if args.direct_variants:
            print("Vepo authors variants directly and runs solo checks in the queue")
        elif args.batch_fork:
            print("Vepo candidate setup uses batch fork")
        print(f"=== {args.workload}, {args.git_pool}, {args.git_integration} ({args.candidates} candidates, {args.slots} workers, {args.dep_files} dep files) ===")
        print(f"{'Metric':38s} | {'Vepo':>14s} | {'Pooled Git':>14s}")
        print("-" * 72)
        print(f"{'Total wall-clock time':38s} | {v['wall_ms']:11.1f} ms | {g['wall_ms']:11.1f} ms")
        print(f"{'Verified integrations/min':38s} | {v['verified_per_min']:14.1f} | {g['verified_per_min']:14.1f}")
        print(f"{'Cleanly integrated (verified in tree)':38s} | {v['verified_present']:11d}/{v['valid_total']:<2d} | {g['verified_present']:11d}/{g['valid_total']:<2d}")
        print(f"{'Failing candidates auto-filtered':38s} | {v['solo_failed_filtered']:14d} | {g['solo_failed_filtered']:14d}")
        print(f"{'Merge conflicts / manual retries':38s} | {v['merge_conflicts_or_interventions']:14d} | {g['merge_conflicts_or_interventions']:14d}")
        print(f"{'Post-run du (includes shared files)':38s} | {v['post_run_du_kb']:11d} KB | {g['post_run_du_kb']:11d} KB")
        if not (v["complete"] and g["complete"]):
            print("Partial integration. Compare coverage before interpreting timings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("agent_workload_bench", main, own_load=4))
