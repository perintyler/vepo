#!/usr/bin/env python3
"""Repeatable head-to-head comparison benchmark for vepo vs git worktree vs CoW clones vs full copies.

Generates a self-contained synthetic TypeScript + JSON repository with a realistic
`node_modules/` tree, then measures:
  1. Workspace spawn latency for N parallel agents
  2. Warm dependency availability (without reinstalling)
  3. Isolated execution latency (cold + warm)
  4. Logical disk footprint (du)
  5. Parallel semantic merge conflict rate across 3 classic multi-agent scenarios:
       - Same symbol: JSDoc edit vs body edit (adjacent lines)
       - Same insertion point: two new functions added to the same file
       - Structured JSON: two new scripts added to `package.json`

Usage:
  python3 scripts/compare.py
  python3 scripts/compare.py --agents 4 --dep-files 2000
  python3 scripts/compare.py --json
  python3 scripts/compare.py --markdown research/06-head-to-head-matrix.md
"""

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)


import argparse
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


def default_vepo_bin() -> str:
    env_bin = os.environ.get("VEPO_BIN")
    if env_bin:
        return env_bin
    repo_root = Path(__file__).resolve().parent.parent
    rel = repo_root / "target" / "release" / "vepo"
    if rel.exists():
        return str(rel)
    found = shutil.which("vepo")
    if found:
        return found
    return str(rel)


def run(cmd, cwd, stdin=None):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, cwd=cwd, input=stdin, capture_output=True, text=True)
    ms = (time.perf_counter() - t0) * 1000.0
    return r, ms


def dir_size_kb(path: Path) -> int:
    """Return apparent/allocated disk usage in KiB via `du -sk`."""
    if not path.exists():
        return 0
    r = subprocess.run(["du", "-sk", str(path)], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return 0
    return int(r.stdout.split()[0])


def fmt_kb(kb: int) -> str:
    if kb >= 1024 * 1024:
        return f"{kb / (1024 * 1024):.2f} GiB"
    if kb >= 1024:
        return f"{kb / 1024:.1f} MiB"
    return f"{kb} KiB"


def fmt_ms(ms: float) -> str:
    if ms >= 1000.0:
        return f"{ms / 1000.0:.2f} s"
    return f"{ms:.1f} ms"


BASE_SERVICE_TS = """import { formatCurrency } from "./util";

/**
 * Process a customer order and return the total.
 */
export function processOrder(amount: number, tax: number): string {
  const total = amount + tax;
  return formatCurrency(total);
}

export function healthCheck(): boolean {
  return true;
}
"""

BASE_UTIL_TS = """export function formatCurrency(n: number): string {
  return `$${n.toFixed(2)}`;
}
"""

BASE_PACKAGE_JSON = """{
  "name": "vepo-compare-mock",
  "version": "1.0.0",
  "scripts": {
    "build": "tsc",
    "test": "node test.js"
  }
}
"""


def create_synthetic_repo(repo_dir: Path, src_files: int, dep_files: int) -> None:
    repo_dir.mkdir(parents=True, exist_ok=True)
    run(["git", "init", "-b", "main"], repo_dir)
    run(["git", "config", "user.email", "bench@vepo.local"], repo_dir)
    run(["git", "config", "user.name", "vepo-bench"], repo_dir)

    (repo_dir / ".gitignore").write_text("node_modules/\ndist/\n")
    (repo_dir / "package.json").write_text(BASE_PACKAGE_JSON)

    src_dir = repo_dir / "src"
    src_dir.mkdir(exist_ok=True)
    (src_dir / "service.ts").write_text(BASE_SERVICE_TS)
    (src_dir / "util.ts").write_text(BASE_UTIL_TS)
    for i in range(src_files):
        (src_dir / f"mod_{i}.ts").write_text(
            f"export function compute_{i}(x: number): number {{\n  return x * {i + 1};\n}}\n"
        )

    run(["git", "add", "."], repo_dir)
    r, _ = run(["git", "commit", "-m", "initial commit"], repo_dir)
    assert r.returncode == 0, r.stderr

    # Populate realistic untracked node_modules/ with .pnpm store + packages
    nm = repo_dir / "node_modules"
    pnpm_store = nm / ".pnpm"
    pnpm_store.mkdir(parents=True, exist_ok=True)

    # Top-level package used by our test check
    pkg0 = nm / "pkg0"
    pkg0.mkdir(parents=True, exist_ok=True)
    (pkg0 / "index.js").write_text("module.exports = { ok: true };\n")

    # Spread remaining dep_files inside node_modules/.pnpm/pkg-<i>/file_<j>.js
    payload = "// synthetic dependency module\n" + ("export const v = 42;\n" * 8)
    per_pkg = 25
    remaining = max(0, dep_files - 1)
    for idx in range(remaining):
        pkg_dir = pnpm_store / f"dep-{idx // per_pkg}@1.0.0" / "node_modules" / f"dep-{idx // per_pkg}"
        pkg_dir.mkdir(parents=True, exist_ok=True)
        (pkg_dir / f"mod_{idx % per_pkg}.js").write_text(payload)


def cow_copy_cmd(src: Path, dst: Path) -> list[str]:
    if platform.system() == "Darwin":
        return ["cp", "-c", "-R", str(src), str(dst)]
    return ["cp", "--reflink=auto", "-R", str(src), str(dst)]


def bench_vepo(
    vepo_bin: str,
    base_repo: Path,
    agents: int,
    tmp_root: Path,
    readiness: bool = False,
) -> dict:
    repo = tmp_root / "repo-vepo"
    r, _ = run(cow_copy_cmd(base_repo, repo), tmp_root)
    if r.returncode != 0:
        shutil.copytree(base_repo, repo)

    r, _ = run([vepo_bin, "init"], repo)
    assert r.returncode == 0, r.stderr

    # 1. Spawn N agents (O(1) deltas)
    spawn_times = []
    for i in range(agents):
        r, ms = run([vepo_bin, "new", f"agent-{i}"], repo)
        assert r.returncode == 0, r.stderr
        spawn_times.append(ms)

    # 2. Zero-checkout targeted edits
    edit_times = []
    for i in range(agents):
        r, ms = run(
            [
                vepo_bin,
                "edit",
                f"agent-{i}",
                f"src/mod_{i}.ts",
                "--replace",
                f"return x * {i + 1};",
                "--with",
                f"return x * {i + 10};",
            ],
            repo,
        )
        assert r.returncode == 0, r.stderr
        edit_times.append(ms)

    # 3. Isolated execution (cold slot warm-up vs warm slot)
    check_cmd = "test -f node_modules/pkg0/index.js && grep -q 'return x \\* 10;' src/mod_0.ts"
    r, cold_run_ms = run([vepo_bin, "run", "agent-0", "--", "sh", "-c", check_cmd], repo)
    assert r.returncode == 0, f"vepo cold run failed: {r.stderr}"

    r, warm_run_ms = run([vepo_bin, "run", "agent-0", "--", "sh", "-c", check_cmd], repo)
    assert r.returncode == 0, f"vepo warm run failed: {r.stderr}"

    # Disk footprint of .vepo/ (deltas + skeleton)
    vepo_dir_kb = dir_size_kb(repo / ".vepo")
    delta_only_kb = dir_size_kb(repo / ".vepo" / "objects") + (
        (repo / ".vepo" / "vepo.db").stat().st_size // 1024
        if (repo / ".vepo" / "vepo.db").exists()
        else 0
    )

    # 4. Merge / Compose 3 classic parallel-agent scenarios
    conflicts = 0
    merge_times = []

    # Scenario 1: Same symbol — JSDoc vs body
    run([vepo_bin, "new", "s1-a"], repo)
    run([vepo_bin, "new", "s1-b"], repo)
    run(
        [
            vepo_bin,
            "edit",
            "s1-a",
            "src/service.ts",
            "--replace",
            "Process a customer order and return the total.",
            "--with",
            "Process a customer order (with tax) and return formatted total.",
        ],
        repo,
    )
    run(
        [
            vepo_bin,
            "edit",
            "s1-b",
            "src/service.ts",
            "--replace",
            "const total = amount + tax;",
            "--with",
            "const total = Math.max(0, amount + tax);",
        ],
        repo,
    )
    r, ms = run([vepo_bin, "compose", "s1-a", "s1-b", "--as", "s1-merged"], repo)
    merge_times.append(ms)
    if r.returncode != 0 or "0 conflicts" not in r.stdout:
        conflicts += 1

    # Scenario 2: Same insertion point — two new functions added at end of src/service.ts
    run([vepo_bin, "new", "s2-a"], repo)
    run([vepo_bin, "new", "s2-b"], repo)
    run(
        [
            vepo_bin,
            "edit",
            "s2-a",
            "src/service.ts",
            "--replace",
            "export function healthCheck(): boolean {\n  return true;\n}",
            "--with",
            "export function healthCheck(): boolean {\n  return true;\n}\n\nexport function helperA(): number {\n  return 1;\n}",
        ],
        repo,
    )
    run(
        [
            vepo_bin,
            "edit",
            "s2-b",
            "src/service.ts",
            "--replace",
            "export function healthCheck(): boolean {\n  return true;\n}",
            "--with",
            "export function healthCheck(): boolean {\n  return true;\n}\n\nexport function helperB(): number {\n  return 2;\n}",
        ],
        repo,
    )
    r, ms = run([vepo_bin, "compose", "s2-a", "s2-b", "--as", "s2-merged"], repo)
    merge_times.append(ms)
    if r.returncode != 0 or "0 conflicts" not in r.stdout:
        conflicts += 1

    # Scenario 3: Structured JSON — two new scripts in package.json
    run([vepo_bin, "new", "s3-a"], repo)
    run([vepo_bin, "new", "s3-b"], repo)
    run(
        [
            vepo_bin,
            "edit",
            "s3-a",
            "package.json",
            "--replace",
            '    "test": "node test.js"',
            "--with",
            '    "test": "node test.js",\n    "lint": "eslint ."',
        ],
        repo,
    )
    run(
        [
            vepo_bin,
            "edit",
            "s3-b",
            "package.json",
            "--replace",
            '    "test": "node test.js"',
            "--with",
            '    "test": "node test.js",\n    "bench": "node bench.js"',
        ],
        repo,
    )
    r, ms = run([vepo_bin, "compose", "s3-a", "s3-b", "--as", "s3-merged"], repo)
    merge_times.append(ms)
    if r.returncode != 0 or "0 conflicts" not in r.stdout:
        conflicts += 1

    readiness_ms = None
    if readiness:
        r_slot = f"readiness-0"
        t0 = time.perf_counter()
        try:
            r_sc, _ = run([vepo_bin, "slot", "create", r_slot], repo)
            assert r_sc.returncode == 0, f"vepo readiness slot create failed: {r_sc.stderr}"
            slot_path = Path(r_sc.stdout.strip())
            r_chk, _ = run(["sh", "-c", "test -f node_modules/pkg0/index.js"], slot_path)
            assert r_chk.returncode == 0, f"vepo readiness dep check failed: {r_chk.stderr}"
            readiness_ms = (time.perf_counter() - t0) * 1000.0
        finally:
            run([vepo_bin, "slot", "remove", "--no-capture", r_slot], repo)

    out = {
        "name": "vepo",
        "spawn_op": "delta_create",
        "spawn_total_ms": sum(spawn_times),
        "spawn_avg_ms": sum(spawn_times) / agents,
        "edit_avg_ms": sum(edit_times) / agents,
        "warm_deps": "Yes (shallow symlink)",
        "cold_run_ms": cold_run_ms,
        "warm_run_ms": warm_run_ms,
        "disk_kb": delta_only_kb,
        "disk_scope": "objects+db",
        "disk_note": f"{fmt_kb(delta_only_kb)} objects+db ({fmt_kb(vepo_dir_kb)} w/ slot)",
        "merge_conflicts": conflicts,
        "merge_total": 3,
        "merge_avg_ms": sum(merge_times) / len(merge_times),
    }
    if readiness_ms is not None:
        out["readiness_ms"] = readiness_ms
    return out


def run_git_merge_scenarios(repo: Path) -> tuple[int, float]:
    """Run the exact same 3 parallel-agent merge scenarios using standard `git merge`."""
    conflicts = 0
    times = []

    def scenario(name: str, rel_path: str, old_a: str, new_a: str, old_b: str, new_b: str):
        nonlocal conflicts
        run(["git", "checkout", "-B", f"{name}-a", "main"], repo)
        p = repo / rel_path
        p.write_text(p.read_text().replace(old_a, new_a, 1))
        run(["git", "add", rel_path], repo)
        run(["git", "commit", "-m", f"{name}-a"], repo)

        run(["git", "checkout", "-B", f"{name}-b", "main"], repo)
        p.write_text(p.read_text().replace(old_b, new_b, 1))
        run(["git", "add", rel_path], repo)
        run(["git", "commit", "-m", f"{name}-b"], repo)

        r, ms = run(["git", "merge", "--no-edit", f"{name}-a"], repo)
        times.append(ms)
        if r.returncode != 0:
            conflicts += 1
            run(["git", "merge", "--abort"], repo)
        run(["git", "checkout", "main"], repo)

    scenario(
        "s1",
        "src/service.ts",
        "Process a customer order and return the total.",
        "Process a customer order (with tax) and return formatted total.",
        "const total = amount + tax;",
        "const total = Math.max(0, amount + tax);",
    )
    scenario(
        "s2",
        "src/service.ts",
        "export function healthCheck(): boolean {\n  return true;\n}",
        "export function healthCheck(): boolean {\n  return true;\n}\n\nexport function helperA(): number {\n  return 1;\n}",
        "export function healthCheck(): boolean {\n  return true;\n}",
        "export function healthCheck(): boolean {\n  return true;\n}\n\nexport function helperB(): number {\n  return 2;\n}",
    )
    scenario(
        "s3",
        "package.json",
        '    "test": "node test.js"',
        '    "test": "node test.js",\n    "lint": "eslint ."',
        '    "test": "node test.js"',
        '    "test": "node test.js",\n    "bench": "node bench.js"',
    )
    return conflicts, sum(times) / len(times)


def bench_worktree(base_repo: Path, agents: int, tmp_root: Path) -> dict:
    repo = tmp_root / "repo-wt"
    r, _ = run(cow_copy_cmd(base_repo, repo), tmp_root)
    if r.returncode != 0:
        shutil.copytree(base_repo, repo)

    wt_parent = tmp_root / "worktrees"
    wt_parent.mkdir(exist_ok=True)

    spawn_times = []
    wt_paths = []
    for i in range(agents):
        wt_path = wt_parent / f"agent-{i}"
        r, ms = run(["git", "worktree", "add", "-b", f"wt-agent-{i}", str(wt_path), "main"], repo)
        assert r.returncode == 0, r.stderr
        spawn_times.append(ms)
        wt_paths.append(wt_path)

    # Check if node_modules exists in worktree
    has_deps = (wt_paths[0] / "node_modules" / "pkg0" / "index.js").exists()

    # Edit in worktree
    t0 = time.perf_counter()
    for i, wt_path in enumerate(wt_paths):
        f = wt_path / f"src/mod_{i}.ts"
        f.write_text(f.read_text().replace(f"return x * {i + 1};", f"return x * {i + 10};", 1))
    edit_avg_ms = ((time.perf_counter() - t0) * 1000.0) / agents

    # Run check command (without deps, only source check passes)
    _, run_ms = run(["sh", "-c", "grep -q 'return x \\* 10;' src/mod_0.ts"], wt_paths[0])

    disk_kb = dir_size_kb(wt_parent)
    conflicts, merge_avg_ms = run_git_merge_scenarios(repo)

    return {
        "name": "git worktree",
        "spawn_op": "worktree_add",
        "spawn_total_ms": sum(spawn_times),
        "spawn_avg_ms": sum(spawn_times) / agents,
        "edit_avg_ms": edit_avg_ms,
        "warm_deps": "Yes" if has_deps else "No (missing `node_modules`)",
        "cold_run_ms": run_ms,
        "warm_run_ms": run_ms,
        "disk_kb": disk_kb,
        "disk_scope": "worktrees_no_deps",
        "disk_note": f"{fmt_kb(disk_kb)} (no deps)",
        "merge_conflicts": conflicts,
        "merge_total": 3,
        "merge_avg_ms": merge_avg_ms,
    }


def bench_cow_clone(base_repo: Path, agents: int, tmp_root: Path) -> dict:
    cow_parent = tmp_root / "cow-clones"
    cow_parent.mkdir(exist_ok=True)

    spawn_times = []
    clones = []
    for i in range(agents):
        dst = cow_parent / f"agent-{i}"
        r, ms = run(cow_copy_cmd(base_repo, dst), tmp_root)
        assert r.returncode == 0, r.stderr
        spawn_times.append(ms)
        clones.append(dst)

    has_deps = (clones[0] / "node_modules" / "pkg0" / "index.js").exists()

    t0 = time.perf_counter()
    for i, clone in enumerate(clones):
        f = clone / f"src/mod_{i}.ts"
        f.write_text(f.read_text().replace(f"return x * {i + 1};", f"return x * {i + 10};", 1))
    edit_avg_ms = ((time.perf_counter() - t0) * 1000.0) / agents

    check_cmd = "test -f node_modules/pkg0/index.js && grep -q 'return x \\* 10;' src/mod_0.ts"
    r, run_ms = run(["sh", "-c", check_cmd], clones[0])
    assert r.returncode == 0, r.stderr

    disk_kb = dir_size_kb(cow_parent)
    conflicts, merge_avg_ms = run_git_merge_scenarios(clones[0])

    label = "CoW clone (`cp -c`)" if platform.system() == "Darwin" else "CoW clone (`--reflink`)"
    return {
        "name": label,
        "spawn_op": "cow_clone",
        "spawn_total_ms": sum(spawn_times),
        "spawn_avg_ms": sum(spawn_times) / agents,
        "edit_avg_ms": edit_avg_ms,
        "warm_deps": "Yes (cloned)" if has_deps else "No",
        "cold_run_ms": run_ms,
        "warm_run_ms": run_ms,
        "disk_kb": disk_kb,
        "disk_scope": "logical_shared_blocks",
        "disk_note": f"{fmt_kb(disk_kb)} logical (shared blocks)",
        "merge_conflicts": conflicts,
        "merge_total": 3,
        "merge_avg_ms": merge_avg_ms,
    }


def bench_full_copy(base_repo: Path, agents: int, tmp_root: Path) -> dict:
    full_parent = tmp_root / "full-copies"
    full_parent.mkdir(exist_ok=True)

    spawn_times = []
    copies = []
    for i in range(agents):
        dst = full_parent / f"agent-{i}"
        r, ms = run(["cp", "-R", str(base_repo), str(dst)], tmp_root)
        assert r.returncode == 0, r.stderr
        spawn_times.append(ms)
        copies.append(dst)

    t0 = time.perf_counter()
    for i, copy in enumerate(copies):
        f = copy / f"src/mod_{i}.ts"
        f.write_text(f.read_text().replace(f"return x * {i + 1};", f"return x * {i + 10};", 1))
    edit_avg_ms = ((time.perf_counter() - t0) * 1000.0) / agents

    check_cmd = "test -f node_modules/pkg0/index.js && grep -q 'return x \\* 10;' src/mod_0.ts"
    r, run_ms = run(["sh", "-c", check_cmd], copies[0])
    assert r.returncode == 0, r.stderr

    disk_kb = dir_size_kb(full_parent)
    conflicts, merge_avg_ms = run_git_merge_scenarios(copies[0])

    return {
        "name": "Full copy (`cp -R`)",
        "spawn_op": "full_copy",
        "spawn_total_ms": sum(spawn_times),
        "spawn_avg_ms": sum(spawn_times) / agents,
        "edit_avg_ms": edit_avg_ms,
        "warm_deps": "Yes (copied)",
        "cold_run_ms": run_ms,
        "warm_run_ms": run_ms,
        "disk_kb": disk_kb,
        "disk_scope": "physical_copy",
        "disk_note": f"{fmt_kb(disk_kb)} physical",
        "merge_conflicts": conflicts,
        "merge_total": 3,
        "merge_avg_ms": merge_avg_ms,
    }


def render_markdown(results: list[dict], meta: dict) -> str:
    extra_meta = ""
    if meta.get("mode"):
        extra_meta += f" · **Mode:** {meta['mode']}"
    if meta.get("corpus"):
        extra_meta += f" · **Corpus:** `{meta['corpus']}`"
    lines = [
        "# `vepo` Head-to-Head Benchmark Matrix",
        "",
        f"> **Environment:** {meta['os']} ({meta['arch']}) · "
        f"**Agents:** {meta['agents']} · "
        f"**Source files:** {meta['src_files']} · "
        f"**`node_modules` files:** {meta['dep_files']} · "
        f"**Base repo size:** {fmt_kb(meta['base_repo_kb'])}{extra_meta}",
        "",
        "| Approach | Spawn Op | Create {n} Delta refs (vepo) / dirs (peers) | Avg / Agent | Warm `node_modules` | Cold / Warm Exec | Disk (`objects+db` for vepo; `du` for peers) | Parallel Merge Conflicts (3 scenarios) | Avg Merge Time |".format(
            n=meta["agents"]
        ),
        "| :--- | :--- | ---: | ---: | :--- | ---: | :--- | :---: | ---: |",
    ]
    for r in results:
        exec_cell = (
            f"{fmt_ms(r['cold_run_ms'])} / {fmt_ms(r['warm_run_ms'])}"
            if r["name"] == "vepo"
            else fmt_ms(r["warm_run_ms"])
        )
        conf_cell = f"**{r['merge_conflicts']} / {r['merge_total']}**"
        lines.append(
            f"| **{r['name']}** "
            f"| `{r.get('spawn_op', 'unknown')}` "
            f"| {fmt_ms(r['spawn_total_ms'])} "
            f"| {fmt_ms(r['spawn_avg_ms'])} "
            f"| {r['warm_deps']} "
            f"| {exec_cell} "
            f"| {r['disk_note']} "
            f"| {conf_cell} "
            f"| {fmt_ms(r['merge_avg_ms'])} |"
        )
    if meta.get("mode") == "readiness":
        lines.extend(["", "### Workspace Readiness Scaffold (`--readiness`)"])
        for r in results:
            if "readiness_ms" in r:
                lines.append(f"- **{r['name']}** (`slot create` + dep check): {fmt_ms(r['readiness_ms'])}")
            else:
                lines.append(
                    f"- **{r['name']}** (`{r.get('spawn_op', 'spawn')}`): {fmt_ms(r['spawn_avg_ms'])} (warm deps: {r['warm_deps']})"
                )
    if meta.get("warm_pool"):
        wp = meta["warm_pool"]
        lines.extend(
            [
                "",
                f"### Warm-Pool Comparison (`--warm-pool`, {wp['agents']} concurrent writes × {wp['rounds']} rounds)",
                "| Backend | Pool setup | Median batch | Notes |",
                "|---|---:|---:|---|",
                f"| **vepo** (warm slots + automatic capture) | {fmt_ms(wp['vepo_setup_ms'])} | **{fmt_ms(wp['vepo_median_ms'])}** | Built-in Delta capture + slot reuse |",
                f"| Pre-pooled `git worktree` (custom snapshot + restore) | {fmt_ms(wp['git_setup_ms'])} | {fmt_ms(wp['git_median_ms'])} | Requires custom pool + tree snapshot/restore harness |",
            ]
        )
    lines.extend(
        [
            "",
            "### Merge Scenarios Tested",
            "1. **Same symbol, doc vs. body:** Agent A updates JSDoc on `processOrder`; Agent B updates its body (adjacent lines).",
            "2. **Same insertion point:** Agent A appends `helperA()`; Agent B appends `helperB()` at the end of `src/service.ts`.",
            "3. **Structured JSON:** Agent A adds `\"lint\"` to `package.json` `scripts`; Agent B adds `\"bench\"` to `package.json` `scripts`.",
            "",
            "",
            "### Optional External Semantic-Merge Baselines",
            *[
                f"- **{name}**: {status}"
                for name, status in meta.get("external_baselines", {}).items()
            ],
            "",
            "_Generated reproducibly by `python3 scripts/compare.py`._",
        ]
    )
    return "\n".join(lines) + "\n"


def probe_external_baselines(tmp_root: Path) -> dict:
    """Optionally probe locally installed mergiraf / weave / jj without requiring them [00-SUMMARY #8]."""
    out = {}
    for tool in ("mergiraf", "weave", "jj"):
        found = shutil.which(tool)
        if not found:
            out[tool] = "not installed (skipped)"
            continue
        if tool == "mergiraf":
            f_base = tmp_root / "ext_base.ts"
            f_ours = tmp_root / "ext_ours.ts"
            f_theirs = tmp_root / "ext_theirs.ts"
            f_base.write_text(BASE_SERVICE_TS)
            f_ours.write_text(BASE_SERVICE_TS + "\nexport function helperA() { return 1; }\n")
            f_theirs.write_text(BASE_SERVICE_TS + "\nexport function helperB() { return 2; }\n")
            r, ms = run([found, "merge", str(f_base), str(f_ours), str(f_theirs)], tmp_root)
            out[tool] = f"installed (`{found}`); same-insertion TS merge rc={r.returncode} in {fmt_ms(ms)}"
        else:
            r, ms = run([found, "--version"], tmp_root)
            ver = (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else "ok"
            out[tool] = f"installed (`{ver}`)"
    return out


def bench_warm_pool(vepo_bin: str, base_repo: Path, agents: int, tmp_root: Path, rounds: int = 5) -> dict:
    """Compare N concurrent 1-file writes across a warm Vepo slot pool vs N pre-pooled reusable git worktrees."""
    import concurrent.futures
    import statistics

    # 1. Setup warm Git worktree pool (with CoW-copied node_modules)
    git_repo = tmp_root / "warmpool-git"
    shutil.copytree(base_repo, git_repo)
    t_gs0 = time.perf_counter()
    wt_dirs = []
    for i in range(agents):
        wt = tmp_root / f"warmpool-wt-{i}"
        run(["git", "worktree", "add", "--detach", str(wt)], git_repo)
        if (git_repo / "node_modules").exists():
            r_cp, _ = run(cow_copy_cmd(git_repo / "node_modules", wt / "node_modules"), git_repo)
            if r_cp.returncode != 0:
                shutil.copytree(git_repo / "node_modules", wt / "node_modules")
        wt_dirs.append(wt)
    git_setup_ms = (time.perf_counter() - t_gs0) * 1000.0

    # 2. Setup warm Vepo slot pool
    vepo_repo = tmp_root / "warmpool-vepo"
    shutil.copytree(base_repo, vepo_repo)
    t_vs0 = time.perf_counter()
    run([vepo_bin, "init"], vepo_repo)
    warm_refs = []
    for i in range(agents):
        ref = f"warm-{i}"
        run([vepo_bin, "new", ref], vepo_repo)
        warm_refs.append(ref)
    with concurrent.futures.ThreadPoolExecutor(max_workers=agents) as ex:
        list(ex.map(lambda r: run([vepo_bin, "run", r, "--", "true"], vepo_repo), warm_refs))
    vepo_setup_ms = (time.perf_counter() - t_vs0) * 1000.0

    # 3. Interleaved timed rounds
    git_times = []
    vepo_times = []
    for rnd in range(rounds):
        def git_worker(idx: int):
            wt = wt_dirs[idx]
            target = wt / "src" / "util.ts"
            target.write_text(f"// git round {rnd} agent {idx}\n" + BASE_UTIL_TS)
            run(["git", "add", "src/util.ts"], wt)
            r_tree, _ = run(["git", "write-tree"], wt)
            tree = r_tree.stdout.strip()
            run(["git", "update-ref", f"refs/pool/r{rnd}-{idx}", tree], wt)
            run(["git", "checkout", "--", "src/util.ts"], wt)

        t0 = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=agents) as ex:
            list(ex.map(git_worker, range(agents)))
        git_times.append((time.perf_counter() - t0) * 1000.0)

        def vepo_worker(idx: int):
            ref = f"v-r{rnd}-{idx}"
            run([vepo_bin, "new", ref], vepo_repo)
            run(
                [
                    vepo_bin,
                    "run",
                    ref,
                    "--",
                    "sh",
                    "-c",
                    f"printf '// vepo round {rnd} agent {idx}\\n' >> src/util.ts",
                ],
                vepo_repo,
            )

        t0 = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=agents) as ex:
            list(ex.map(vepo_worker, range(agents)))
        vepo_times.append((time.perf_counter() - t0) * 1000.0)

    return {
        "agents": agents,
        "rounds": rounds,
        "git_setup_ms": round(git_setup_ms, 2),
        "vepo_setup_ms": round(vepo_setup_ms, 2),
        "git_median_ms": round(statistics.median(git_times), 2),
        "vepo_median_ms": round(statistics.median(vepo_times), 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Repeatable head-to-head comparison benchmark for vepo")
    parser.add_argument("--agents", type=int, default=4, help="Number of parallel agents to spawn (default: 4)")
    parser.add_argument("--src-files", type=int, default=40, help="Number of synthetic TS source files (default: 40)")
    parser.add_argument("--dep-files", type=int, default=2000, help="Number of files in node_modules (default: 2000)")
    parser.add_argument("--vepo-bin", default=default_vepo_bin(), help="Path to vepo binary")
    parser.add_argument(
        "--readiness",
        action="store_true",
        help="Opt-in workspace-readiness benchmark scaffold (measures slot readiness alongside legacy comparison)",
    )
    parser.add_argument(
        "--corpus",
        type=Path,
        default=None,
        help="Opt-in external repository/corpus path scaffold (records corpus metadata; uses compatible repo if provided)",
    )
    parser.add_argument(
        "--warm-pool",
        action="store_true",
        help="Also benchmark N concurrent writes on warm Vepo slots vs N pre-pooled reusable git worktrees",
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of Markdown")
    parser.add_argument("--markdown", type=Path, default=None, help="Also write Markdown table to this file")
    args = parser.parse_args()

    if not Path(args.vepo_bin).exists():
        print(f"vepo binary not found at {args.vepo_bin}. Run `cargo build --release` first.", file=sys.stderr)
        sys.exit(1)

    if args.corpus is not None and not args.corpus.is_dir():
        print(f"corpus path not found or not a directory: {args.corpus}", file=sys.stderr)
        sys.exit(1)

    tmp_root = Path(tempfile.mkdtemp(prefix="vepo-compare-"))
    try:
        base_repo = tmp_root / "base-repo"
        corpus_meta = None
        if args.corpus is not None:
            corpus_resolved = args.corpus.resolve()
            corpus_meta = str(corpus_resolved)
            if (corpus_resolved / ".git").exists() and (corpus_resolved / "src" / "service.ts").exists():
                r_cp, _ = run(cow_copy_cmd(corpus_resolved, base_repo), tmp_root)
                if r_cp.returncode != 0:
                    shutil.copytree(corpus_resolved, base_repo)
            else:
                print(
                    f"NOTE: --corpus scaffold received {corpus_resolved} (missing synthetic benchmark targets); "
                    "running synthetic fixture with corpus metadata recorded.",
                    file=sys.stderr,
                )
                create_synthetic_repo(base_repo, args.src_files, args.dep_files)
        else:
            create_synthetic_repo(base_repo, args.src_files, args.dep_files)
        base_kb = dir_size_kb(base_repo)

        results = [
            bench_vepo(args.vepo_bin, base_repo, args.agents, tmp_root, readiness=args.readiness),
            bench_worktree(base_repo, args.agents, tmp_root),
            bench_cow_clone(base_repo, args.agents, tmp_root),
            bench_full_copy(base_repo, args.agents, tmp_root),
        ]
        meta = {
            "os": f"{platform.system()} {platform.release()}",
            "arch": platform.machine(),
            "agents": args.agents,
            "src_files": args.src_files,
            "dep_files": args.dep_files,
            "base_repo_kb": base_kb,
            "external_baselines": probe_external_baselines(tmp_root),
            "load": bench_guard.record(),
        }
        if args.readiness:
            meta["mode"] = "readiness"
        if args.warm_pool:
            meta["warm_pool"] = bench_warm_pool(args.vepo_bin, base_repo, args.agents, tmp_root)
        if corpus_meta is not None:
            meta["corpus"] = corpus_meta

        if args.json:
            print(json.dumps({"meta": meta, "results": results}, indent=2))
        else:
            md = render_markdown(results, meta)
            print(md)
            if args.markdown:
                args.markdown.parent.mkdir(parents=True, exist_ok=True)
                args.markdown.write_text(md)
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("compare", main, own_load=4))
