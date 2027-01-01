#!/usr/bin/env python3
"""
vepo Closed-Loop Performance Gate (`scripts/perf_gate.py`).

Measures all priority-ordered P0–P3 targets documented in `docs/PERFORMANCE_TARGETS.md`
against a release `vepo` binary on isolated temp repositories, compares against
target budgets and optional baseline JSON, and exits non-zero if any target fails.

Usage:
  python3 scripts/perf_gate.py
  python3 scripts/perf_gate.py --save-baseline .notes/perf/baseline.json
  python3 scripts/perf_gate.py --baseline .notes/perf/baseline.json
"""

from __future__ import annotations

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)


import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
from queue_land import queue_then_land  # noqa: E402


REPO_ROOT = Path(__file__).resolve().parent.parent

P0_CORRECTNESS_GATES: list[tuple[str, str]] = [
    ("grep_parity_correctness", "100% parity (VTR4 + >2 MiB + regex)"),
    ("slot_lifecycle_safety", "0 lost edits, 0 live-slot GC"),
    ("queue_exit_and_bisect_ops", "≤ 5 checks & non-zero on all-fail"),
    ("ast_structural_coverage_pct", "≥ 75% Tier-1 coverage (100% exact)"),
]

PRIORITY_GROUPS: list[tuple[str, str, list[tuple[str, float]]]] = [
    (
        "P1",
        "Daily Inner Loop & Parallel Swarms",
        [
            ("cold_slot_wave_4x_ms", 750.0),
            ("warm_slot_wave_4x_ms", 100.0),
            ("cold_slot_3k_ms", 400.0),
            ("warm_slot_3k_ms", 50.0),
            ("rollforward_3k_5f_ms", 60.0),
            ("status_30d_ms", 35.0),
            ("slot_sync_clean_ms", 15.0),
            ("lease_exec_cli_3k_ms", 28.0),
            ("lease_exec_nocap_3k_ms", 65.0),
            ("cli_grep_3k_warm_ms", 12.0),
            ("cli_grep_3k_scoped_ms", 12.0),
            ("trigram_inc_update_5f_ms", 15.0),
            ("cli_grep_2char_3k_ms", 15.0),
            ("queue_bisect_3d_ms", 350.0),
            ("queue_4d_1bad_ms", 350.0),
            ("merge_driver_file_ms", 15.0),
            ("spawn_4_agents_ms", 60.0),
        ],
    ),
    (
        "P2",
        "Scale, Disk & Memory Hygiene",
        [
            ("rollforward_3k_all_ms", 350.0),
            ("large_write_10mb_text_ms", 35.0),
            ("large_write_50mb_bin_ms", 45.0),
            ("disk_100d_500e_mb", 4.0),
            ("cas_compression_ratio_text", 3.0),
            ("gc_reclaim_unreferenced_pct", 95.0),
            ("rss_grep_3k_mb", 20.0),
        ],
    ),
    (
        "P3",
        "Micro-Latency Guardrails (Non-Flaky Ceilings)",
        [
            ("cli_edit_ts_ms", 15.0),
            ("mcp_read_ms", 0.50),
            ("mcp_edit_ms", 1.00),
            ("mcp_grep_ms", 0.80),
            ("mcp_grep_2char_ms", 1.50),
            ("sym_lookup_mcp_ms", 0.20),
            ("read_symbol_mcp_ms", 0.25),
            ("read_lines_large_mcp_ms", 0.20),
            ("mcp_compose_ms", 0.50),
        ],
    ),
]

TARGETS: dict[str, float] = {
    k: target for _, _, items in PRIORITY_GROUPS for k, target in items
}

HIGHER_IS_BETTER: set[str] = {
    "cas_compression_ratio_text",
    "gc_reclaim_unreferenced_pct",
}

SCALE_PROFILES: dict[str, int] = {
    "standard": 3000,
    "large": 10000,
    "monorepo": 25000,
    "monorepo-real": 3000,
}

MONOREPO_REAL_METRICS: list[tuple[str, str]] = [
    ("dirty_host_cold_slot_ms", "polyglot .ts/.vue/.rb/.yaml + dirty/untracked/ignored host"),
    ("physical_apfs_disk_delta_4x_mb", "du -sk physical delta across skeleton dir (4 slots)"),
    ("lockfile_2level_lift_2mb_ms", "2 MiB pnpm-lock.yaml parallel lift + compose (0 conflicts)"),
]


def file_sha256(path: str) -> str | None:
    p = Path(path)
    if not p.is_file():
        return None
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def metric_unit(key: str) -> str:
    if key.endswith("_mb"):
        return "MB"
    if key.endswith("_pct"):
        return "%"
    if "ratio" in key:
        return "×"
    return "ms"


def default_vepo_bin() -> str:
    if env_bin := os.environ.get("VEPO_BIN"):
        return env_bin
    rel = REPO_ROOT / "target/release/vepo"
    if rel.exists():
        return str(rel)
    return shutil.which("vepo") or str(rel)


def run(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    stdin_data: str | None = None,
    timeout: float = 120.0,
) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    p = subprocess.run(
        cmd,
        cwd=str(cwd),
        input=stdin_data,
        text=True,
        capture_output=True,
        env=env,
        timeout=timeout,
    )
    return p.returncode, p.stdout, p.stderr, (time.perf_counter() - t0) * 1000.0


def measure_rss_mb(
    cmd: list[str], cwd: Path, env: dict[str, str], allowed_rcs: tuple[int, ...] = (0,)
) -> float:
    if platform.system() == "Darwin":
        rc, _, err, _ = run(["/usr/bin/time", "-l", *cmd], cwd, env)
        assert rc in allowed_rcs, f"measure_rss_mb command failed (rc={rc}): {err}"
        m = re.search(r"(\d+)\s+maximum resident set size", err)
        rss = int(m.group(1)) / (1024.0 * 1024.0) if m else 0.0
    else:
        rc, _, err, _ = run(["/usr/bin/time", "-v", *cmd], cwd, env)
        assert rc in allowed_rcs, f"measure_rss_mb command failed (rc={rc}): {err}"
        m = re.search(r"Maximum resident set size \(kbytes\):\s*(\d+)", err)
        rss = int(m.group(1)) / 1024.0 if m else 0.0
    assert rss > 0.0, f"failed to measure RSS (got {rss}): {err}"
    return rss


def git_init(repo: Path, env: dict[str, str]) -> None:
    run(["git", "init", "-b", "main", "-q"], repo, env)
    run(["git", "config", "user.email", "perf@vepo.local"], repo, env)
    run(["git", "config", "user.name", "Vepo Perf"], repo, env)


def git_commit(repo: Path, msg: str, env: dict[str, str]) -> None:
    run(["git", "add", "-A"], repo, env)
    rc, _, err, _ = run(["git", "commit", "-q", "-m", msg], repo, env)
    assert rc == 0, f"git commit failed: {err}"


def mcp_call(proc: subprocess.Popen[str], req_id: int, name: str, arguments: dict[str, Any]) -> tuple[dict[str, Any], float]:
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    })
    assert proc.stdin and proc.stdout
    t0 = time.perf_counter()
    proc.stdin.write(payload + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    dt = (time.perf_counter() - t0) * 1000.0
    assert line, f"MCP server closed stdout unexpectedly on {name} (id={req_id})"
    resp = json.loads(line)
    assert "error" not in resp, f"MCP JSON-RPC error on {name}: {resp}"
    result = resp.get("result")
    assert isinstance(result, dict), f"MCP missing result on {name}: {resp}"
    assert result.get("isError") is not True, f"MCP tool error on {name}: {resp}"
    return resp, dt


def dir_size_bytes(path: Path) -> int:
    total = 0
    if not path.exists():
        return 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def dir_size_mb(path: Path) -> float:
    return dir_size_bytes(path) / (1024.0 * 1024.0)


def physical_disk_kb(path: Path) -> int:
    if not path.exists():
        return 0
    p = subprocess.run(
        ["du", "-sk", str(path)],
        text=True,
        capture_output=True,
        check=False,
    )
    if p.returncode != 0 or not p.stdout.strip():
        return 0
    return int(p.stdout.strip().split()[0])


def run_benchmarks(
    vepo: str,
    scale_files: int,
    run_meta: dict[str, Any] | None = None,
    scale_profile: str = "standard",
) -> dict[str, float]:
    metrics: dict[str, float] = {}
    with tempfile.TemporaryDirectory(prefix="vepo-perf-gate-", ignore_cleanup_errors=True) as td:
        root = Path(td)
        env = os.environ.copy()
        env["VEPO_SKELETON_DIR"] = str(root / "cache/skeletons")
        env["VEPO_DEP_CACHE_DIR"] = str(root / "cache/dep-envs")
        env["VEPO_INDEX_DIR"] = str(root / "cache/index")

        # -----------------------------------------------------------------
        # 1. Build 3,000-file TS repo
        # -----------------------------------------------------------------
        repo = root / "repo-3k"
        repo.mkdir()
        git_init(repo, env)
        pkgs = 10
        per_pkg = max(1, scale_files // pkgs)
        for p_idx in range(pkgs):
            d = repo / "packages" / f"pkg-{p_idx}" / "src"
            d.mkdir(parents=True)
            for f_idx in range(per_pkg):
                (d / f"mod_{f_idx:04d}.ts").write_text(
                    f"export function fn_{p_idx}_{f_idx}(x: number): number {{\n  return x + {f_idx};\n}}\n"
                )
        git_commit(repo, f"C1: {scale_files} files", env)
        run([vepo, "init"], repo, env)

        # Spawn 4 agents
        t0 = time.perf_counter()
        for i in range(4):
            rc, _, err, _ = run([vepo, "new", f"a{i}"], repo, env)
            assert rc == 0, err
        metrics["spawn_4_agents_ms"] = (time.perf_counter() - t0) * 1000.0

        # Cold slot build (3k files)
        rc, _, err, cold_ms = run([vepo, "run", "--no-capture", "a0", "--", "/usr/bin/true"], repo, env)
        assert rc == 0, err
        metrics["cold_slot_3k_ms"] = cold_ms

        # Warm slot unleased (3k files, median of 5)
        warm_ts = []
        for _ in range(5):
            rc, _, err, ms = run([vepo, "run", "a0", "--", "/usr/bin/true"], repo, env)
            assert rc == 0, err
            warm_ts.append(ms)
        metrics["warm_slot_3k_ms"] = statistics.median(warm_ts)

        # Leased execution (capture & --no-capture) + slot sync
        rc, _, err, _ = run([vepo, "lease", "start", "a0"], repo, env)
        assert rc == 0, err
        lease_cap, lease_nocap, sync_ts = [], [], []
        for _ in range(5):
            rc, _, err, ms = run([vepo, "run", "a0", "--", "/usr/bin/true"], repo, env)
            assert rc == 0, err
            lease_cap.append(ms)
        for _ in range(5):
            rc, _, err, ms = run([vepo, "run", "--no-capture", "a0", "--", "/usr/bin/true"], repo, env)
            assert rc == 0, err
            lease_nocap.append(ms)
        for _ in range(5):
            rc, _, err, ms = run([vepo, "slot", "sync", "a0"], repo, env)
            assert rc == 0, err
            sync_ts.append(ms)
        rc_end, _, err_end, _ = run([vepo, "lease", "end", "a0"], repo, env)
        assert rc_end == 0, f"lease end failed: {err_end}" 
        metrics["lease_exec_cli_3k_ms"] = statistics.median(lease_cap)
        metrics["lease_exec_nocap_3k_ms"] = statistics.median(lease_nocap)
        metrics["slot_sync_clean_ms"] = statistics.median(sync_ts)

        # Warm trigram index, then measure CLI broad grep, scoped grep, RSS, and edit
        run([vepo, "grep", "a0", "NONEXISTENT_TOKEN_ABC"], repo, env)  # builds .tri
        g_warm, g_scoped, edit_ts = [], [], []
        for _ in range(5):
            _, _, _, ms = run([vepo, "grep", "a0", "NONEXISTENT_TOKEN_ABC"], repo, env)
            g_warm.append(ms)
        for _ in range(5):
            _, _, _, ms = run([vepo, "grep", "a0", "NONEXISTENT_TOKEN_ABC", "packages/pkg-0"], repo, env)
            g_scoped.append(ms)
        g_2char = []
        for _ in range(5):
            _, _, _, ms = run([vepo, "grep", "a0", "zz"], repo, env)
            g_2char.append(ms)
        metrics["cli_grep_3k_warm_ms"] = statistics.median(g_warm)
        metrics["cli_grep_3k_scoped_ms"] = statistics.median(g_scoped)
        metrics["cli_grep_2char_3k_ms"] = statistics.median(g_2char)
        metrics["rss_grep_3k_mb"] = measure_rss_mb(
            [vepo, "grep", "a0", "NONEXISTENT_TOKEN_ABC"], repo, env, allowed_rcs=(1,)
        )

        for i in range(5):
            rc, _, err, ms = run(
                [vepo, "edit", "a1", "packages/pkg-0/src/mod_0000.ts", "--stdin"],
                repo, env,
                stdin_data=f"export function fn_0_0(x: number): number {{\n  return x + {100 + i};\n}}\n",
            )
            assert rc == 0, err
            edit_ts.append(ms)
        metrics["cli_edit_ts_ms"] = statistics.median(edit_ts)

        # Persistent MCP benchmarks (read, edit, grep, 2-char grep, symbol lookup, read_symbol, read_lines_large, compose)
        run(
            [vepo, "edit", "a2", "packages/pkg-0/src/mod_0001.ts", "--stdin"],
            repo, env,
            stdin_data="export function fn_0_1(x: number): number {\n  return x + 999;\n}\n",
        )
        large_10k = "".join(f"export const LINE_{i:05d} = {i};\n" for i in range(10000))
        tmp_10k = root / "large_10k.ts"
        tmp_10k.write_text(large_10k)
        rc_10k, _, err_10k, _ = run(
            [vepo, "edit", "a3", "packages/pkg-0/src/large_10k.ts", "--file", str(tmp_10k)],
            repo,
            env,
        )
        assert rc_10k == 0, err_10k
        tmp_10k.unlink(missing_ok=True)
        proc = subprocess.Popen(
            [vepo, "mcp"],
            cwd=str(repo),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        try:
            assert proc.stdin and proc.stdout
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n")
            proc.stdin.flush()
            proc.stdout.readline()

            # Warmup 1 call each
            mcp_call(proc, 2, "vepo_read", {"delta": "a1", "path": "packages/pkg-0/src/mod_0000.ts"})
            mcp_call(proc, 3, "vepo_grep", {"delta": "a1", "pattern": "NONEXISTENT_TOKEN_ABC"})

            req_id = 10
            m_read, m_edit, m_grep, m_grep_2char, m_sym_lookup, m_read_sym, m_read_lines, m_comp = (
                [],
                [],
                [],
                [],
                [],
                [],
                [],
                [],
            )
            for _ in range(15):
                _, ms = mcp_call(proc, req_id, "vepo_read", {"delta": "a1", "path": "packages/pkg-0/src/mod_0000.ts"})
                req_id += 1
                m_read.append(ms)
            for i in range(10):
                _, ms = mcp_call(proc, req_id, "vepo_edit", {
                    "delta": "a1",
                    "path": "packages/pkg-0/src/mod_0000.ts",
                    "content": f"export function fn_0_0(x: number): number {{\n  return x + {200 + i};\n}}\n",
                })
                req_id += 1
                m_edit.append(ms)
            for _ in range(15):
                _, ms = mcp_call(proc, req_id, "vepo_grep", {"delta": "a1", "pattern": "NONEXISTENT_TOKEN_ABC"})
                req_id += 1
                m_grep.append(ms)
            # 2-char literal grep (1 warmup + median of 10)
            mcp_call(proc, req_id, "vepo_grep", {"delta": "a1", "pattern": "zz"})
            req_id += 1
            for _ in range(10):
                _, ms = mcp_call(proc, req_id, "vepo_grep", {"delta": "a1", "pattern": "zz"})
                req_id += 1
                m_grep_2char.append(ms)
            # O(1) repo-wide symbol lookup (1 warmup + median of 15)
            mcp_call(proc, req_id, "vepo_grep", {"delta": "a1", "pattern": "fn_0_0", "def_only": True})
            req_id += 1
            for _ in range(15):
                _, ms = mcp_call(proc, req_id, "vepo_grep", {"delta": "a1", "pattern": "fn_0_0", "def_only": True})
                req_id += 1
                m_sym_lookup.append(ms)
            # Single-symbol read (1 warmup + median of 15)
            mcp_call(proc, req_id, "vepo_read", {"delta": "a1", "path": "packages/pkg-0/src/mod_0000.ts", "symbol": "fn_0_0"})
            req_id += 1
            for _ in range(15):
                _, ms = mcp_call(proc, req_id, "vepo_read", {"delta": "a1", "path": "packages/pkg-0/src/mod_0000.ts", "symbol": "fn_0_0"})
                req_id += 1
                m_read_sym.append(ms)
            # Large-file O(1) line-range read on 10,000-line file (1 warmup + median of 15)
            mcp_call(proc, req_id, "vepo_read", {"delta": "a3", "path": "packages/pkg-0/src/large_10k.ts", "start_line": 8000, "end_line": 8050})
            req_id += 1
            for _ in range(15):
                _, ms = mcp_call(proc, req_id, "vepo_read", {"delta": "a3", "path": "packages/pkg-0/src/large_10k.ts", "start_line": 8000, "end_line": 8050})
                req_id += 1
                m_read_lines.append(ms)
            for _ in range(10):
                _, ms = mcp_call(proc, req_id, "vepo_compose", {"deltas": ["a1", "a2"]})
                req_id += 1
                m_comp.append(ms)
            metrics["mcp_read_ms"] = statistics.median(m_read)
            metrics["mcp_edit_ms"] = statistics.median(m_edit)
            metrics["mcp_grep_ms"] = statistics.median(m_grep)
            metrics["mcp_grep_2char_ms"] = statistics.median(m_grep_2char)
            metrics["sym_lookup_mcp_ms"] = statistics.median(m_sym_lookup)
            metrics["read_symbol_mcp_ms"] = statistics.median(m_read_sym)
            metrics["read_lines_large_mcp_ms"] = statistics.median(m_read_lines)
            metrics["mcp_compose_ms"] = statistics.median(m_comp)
        finally:
            proc.terminate()
            proc.wait(timeout=5)

        # Incremental roll-forward: 5-file commit
        for i in range(5):
            (repo / "packages/pkg-0/src" / f"mod_000{i}.ts").write_text(
                f"export function fn_0_{i}(x: number): number {{\n  return x + {500 + i};\n}}\n"
            )
        git_commit(repo, "C2: 5 files", env)
        run([vepo, "new", "rf5"], repo, env)
        rc, _, err, rf5_ms = run([vepo, "run", "--no-capture", "rf5", "--", "/usr/bin/true"], repo, env)
        assert rc == 0, err
        metrics["rollforward_3k_5f_ms"] = rf5_ms
        # Merkle-incremental VTR5 trigram update after 5-file commit
        rc_tri, _, err_tri, tri_inc_ms = run(
            [vepo, "grep", "rf5", "NONEXISTENT_TOKEN_ABC"], repo, env
        )
        assert rc_tri in (0, 1), f"incremental trigram grep failed: {err_tri}"
        metrics["trigram_inc_update_5f_ms"] = tri_inc_ms

        # Incremental roll-forward: all 3,000 files changed
        for p_idx in range(pkgs):
            d = repo / "packages" / f"pkg-{p_idx}" / "src"
            for f_idx in range(per_pkg):
                (d / f"mod_{f_idx:04d}.ts").write_text(
                    f"export function fn_{p_idx}_{f_idx}(x: number): number {{\n  return x + {1000 + f_idx};\n}}\n"
                )
        git_commit(repo, "C3: all 3k files changed", env)
        run([vepo, "new", "rf3k"], repo, env)
        rc, _, err, rf3k_ms = run([vepo, "run", "--no-capture", "rf3k", "--", "/usr/bin/true"], repo, env)
        assert rc == 0, err
        metrics["rollforward_3k_all_ms"] = rf3k_ms

        # -----------------------------------------------------------------
        # 2. Speculative `vepo queue` (3 deltas, 1 bad)
        # -----------------------------------------------------------------
        qrepo = root / "repo-queue"
        qrepo.mkdir()
        git_init(qrepo, env)
        (qrepo / "calc.py").write_text("def add(a, b):\n    return a + b\n")
        (qrepo / "test_calc.py").write_text(
            "import calc\nassert calc.add(2, 3) == 5\n"
            "if hasattr(calc, 'mul'): assert calc.mul(2, 3) == 6\n"
            "if hasattr(calc, 'bad'): assert calc.bad() == 42\n"
        )
        git_commit(qrepo, "init", env)
        run([vepo, "init"], qrepo, env)
        run([vepo, "new", "qa"], qrepo, env)
        run([vepo, "edit", "qa", "calc.py", "--stdin"], qrepo, env,
            stdin_data="def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n")
        run([vepo, "new", "qb"], qrepo, env)
        run([vepo, "edit", "qb", "calc.py", "--stdin"], qrepo, env,
            stdin_data="def add(a, b):\n    return a + b\n\ndef bad():\n    return 999\n")
        run([vepo, "new", "qc"], qrepo, env)
        run([vepo, "edit", "qc", "ok.txt", "--stdin"], qrepo, env, stdin_data="ok\n")
        # Warm slot first so queue measures steady-state throughput
        run([vepo, "run", "--no-capture", "qa", "--", "/usr/bin/true"], qrepo, env)
        # `vepo queue --land` is unavailable (exit 6), so this times the supported sequence:
        # queue check, compose the accepted Deltas, `vepo land`. See queue_land.py.
        ql = queue_then_land(vepo, ["qa", "qb", "qc"], ["python3", "test_calc.py"], qrepo, env)
        assert ql.rc == 0, f"{ql.stage}: {ql.stderr}"
        assert ql.accepted == ["qa", "qc"] and ql.landed_oid, ql.summary()
        assert (qrepo / "ok.txt").is_file() and "def bad" not in (qrepo / "calc.py").read_text(), ql.summary()
        metrics["queue_bisect_3d_ms"] = ql.total_ms
        metrics["queue_bisect_3d_check_ms"] = ql.queue_ms

        # -----------------------------------------------------------------
        # 3. Disk footprint: 100 deltas, 500 edits (via persistent MCP for speed)
        # -----------------------------------------------------------------
        drepo = root / "repo-disk"
        drepo.mkdir()
        git_init(drepo, env)
        (drepo / "app.ts").write_text("export function base(x: number) {\n  return x;\n}\n")
        git_commit(drepo, "init", env)
        run([vepo, "init"], drepo, env)
        for i in range(100):
            run([vepo, "new", f"d{i}"], drepo, env)
        dproc = subprocess.Popen(
            [vepo, "mcp"],
            cwd=str(drepo),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        try:
            assert dproc.stdin and dproc.stdout
            dproc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n")
            dproc.stdin.flush()
            dproc.stdout.readline()
            rid = 2
            for e in range(500):
                d_idx = e % 100
                mcp_call(dproc, rid, "vepo_edit", {
                    "delta": f"d{d_idx}",
                    "path": "app.ts",
                    "content": f"export function base(x: number) {{\n  return x + {e};\n}}\n",
                })
                rid += 1
        finally:
            dproc.terminate()
            dproc.wait(timeout=5)
        metrics["disk_100d_500e_mb"] = dir_size_mb(drepo / ".vepo")

        # -----------------------------------------------------------------
        # 4. P1: 4x concurrent slot waves (cold & warm) on 2,000-file repo
        # -----------------------------------------------------------------
        wrepo = root / "repo-wave-2k"
        wrepo.mkdir()
        git_init(wrepo, env)
        wave_files = min(2000, scale_files)
        w_pkgs = 10
        w_per_pkg = max(1, wave_files // w_pkgs)
        for p_idx in range(w_pkgs):
            d = wrepo / "packages" / f"pkg-{p_idx}" / "src"
            d.mkdir(parents=True)
            for f_idx in range(w_per_pkg):
                (d / f"mod_{f_idx:04d}.ts").write_text(
                    f"export function wave_{p_idx}_{f_idx}(x: number): number {{\n  return x + {f_idx};\n}}\n"
                )
        git_commit(wrepo, f"init: {wave_files} files", env)
        run([vepo, "init"], wrepo, env)

        def _slot_create(name: str) -> tuple[int, str]:
            rc, _, err, _ = run([vepo, "slot", "create", name], wrepo, env)
            return rc, err

        cold_names = [f"w{i}" for i in range(4)]
        cold_released = False
        try:
            t0 = time.perf_counter()
            with ThreadPoolExecutor(max_workers=4) as ex:
                futs = [ex.submit(_slot_create, name) for name in cold_names]
                results = [f.result() for f in futs]
            metrics["cold_slot_wave_4x_ms"] = (time.perf_counter() - t0) * 1000.0
            for rc, err in results:
                assert rc == 0, f"cold slot wave failed: {err}"

            # Release all 4 slots back to the warm pool, then re-acquire 4 concurrently
            for name in cold_names:
                rc, _, err, _ = run([vepo, "slot", "remove", "--no-capture", name], wrepo, env)
                assert rc == 0, f"slot remove failed: {err}"
            cold_released = True
        finally:
            if not cold_released:
                for name in cold_names:
                    run([vepo, "slot", "remove", "--no-capture", name], wrepo, env)

        warm_names = [f"rw{i}" for i in range(4)]
        try:
            t0 = time.perf_counter()
            with ThreadPoolExecutor(max_workers=4) as ex:
                futs = [ex.submit(_slot_create, name) for name in warm_names]
                results = [f.result() for f in futs]
            metrics["warm_slot_wave_4x_ms"] = (time.perf_counter() - t0) * 1000.0
            for rc, err in results:
                assert rc == 0, f"warm slot wave failed: {err}"
        finally:
            for name in warm_names:
                run([vepo, "slot", "remove", "--no-capture", name], wrepo, env)

        if run_meta is not None:
            run_meta.update({
                "scale_files_requested": scale_files,
                "scale_files_actual": pkgs * per_pkg,
                "wave_files_actual": w_pkgs * w_per_pkg,
                "wave_dep_files": 0,
                "cache_state": {
                    "isolated_temp_dirs": True,
                    "skeleton_dir": "temp",
                    "dep_cache_dir": "temp",
                    "index_dir": "temp",
                },
            })

        # -----------------------------------------------------------------
        # 5. P1: `vepo status` with 30 active deltas
        # -----------------------------------------------------------------
        srepo = root / "repo-status-30d"
        srepo.mkdir()
        git_init(srepo, env)
        (srepo / "app.ts").write_text("export function base(x: number): number {\n  return x;\n}\n")
        git_commit(srepo, "init", env)
        run([vepo, "init"], srepo, env)
        for i in range(30):
            rc, _, err, _ = run([vepo, "new", f"s{i}"], srepo, env)
            assert rc == 0, err
        # Warm up 1 status call, then measure median of 5
        rc, _, err, _ = run([vepo, "status"], srepo, env)
        assert rc == 0, err
        st_times = []
        for _ in range(5):
            rc, _, err, ms = run([vepo, "status"], srepo, env)
            assert rc == 0, err
            st_times.append(ms)
        metrics["status_30d_ms"] = statistics.median(st_times)

        # -----------------------------------------------------------------
        # 6. P1: Speculative `vepo queue` + `vepo land` (4 deltas, 1 bad)
        # -----------------------------------------------------------------
        q4repo = root / "repo-queue-4d"
        q4repo.mkdir()
        git_init(q4repo, env)
        (q4repo / "calc.py").write_text("def add(a, b):\n    return a + b\n")
        (q4repo / "test_calc.py").write_text(
            "import calc\nassert calc.add(2, 3) == 5\n"
            "if hasattr(calc, 'mul'): assert calc.mul(2, 3) == 6\n"
            "if hasattr(calc, 'bad'): assert calc.bad() == 42\n"
        )
        git_commit(q4repo, "init", env)
        run([vepo, "init"], q4repo, env)
        run([vepo, "new", "q0"], q4repo, env)
        run(
            [vepo, "edit", "q0", "calc.py", "--stdin"],
            q4repo,
            env,
            stdin_data="def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n",
        )
        run([vepo, "new", "q1"], q4repo, env)
        run(
            [vepo, "edit", "q1", "calc.py", "--stdin"],
            q4repo,
            env,
            stdin_data="def add(a, b):\n    return a + b\n\ndef bad():\n    return 999\n",
        )
        run([vepo, "new", "q2"], q4repo, env)
        run([vepo, "edit", "q2", "ok1.txt", "--stdin"], q4repo, env, stdin_data="ok1\n")
        run([vepo, "new", "q3"], q4repo, env)
        run([vepo, "edit", "q3", "ok2.txt", "--stdin"], q4repo, env, stdin_data="ok2\n")
        run([vepo, "run", "--no-capture", "q0", "--", "/usr/bin/true"], q4repo, env)
        ql4 = queue_then_land(vepo, ["q0", "q1", "q2", "q3"], ["python3", "test_calc.py"], q4repo, env)
        assert ql4.rc == 0, f"{ql4.stage}: {ql4.stderr}"
        assert ql4.accepted == ["q0", "q2", "q3"] and ql4.landed_oid, ql4.summary()
        assert (q4repo / "ok2.txt").is_file() and "def bad" not in (q4repo / "calc.py").read_text(), ql4.summary()
        metrics["queue_4d_1bad_ms"] = ql4.total_ms
        metrics["queue_4d_1bad_check_ms"] = ql4.queue_ms

        # -----------------------------------------------------------------
        # 7. P1: Standalone `vepo merge-driver` on 3-way TypeScript file
        # -----------------------------------------------------------------
        mdir = root / "merge-driver"
        mdir.mkdir()
        base_ts = mdir / "base.ts"
        ours_ts = mdir / "ours.ts"
        theirs_ts = mdir / "theirs.ts"
        out_ts = mdir / "out.ts"
        base_ts.write_text(
            "export function alpha(x: number): number {\n  return x + 1;\n}\n\n"
            "export function beta(y: number): number {\n  return y + 2;\n}\n"
        )
        ours_ts.write_text(
            "export function alpha(x: number): number {\n  return x + 10;\n}\n\n"
            "export function beta(y: number): number {\n  return y + 2;\n}\n"
        )
        theirs_ts.write_text(
            "export function alpha(x: number): number {\n  return x + 1;\n}\n\n"
            "export function beta(y: number): number {\n  return y + 20;\n}\n"
        )
        # Warmup 1 call, then median of 5
        rc, _, err, _ = run(
            [vepo, "merge-driver", str(base_ts), str(ours_ts), str(theirs_ts), "src/app.ts", "-o", str(out_ts)],
            mdir,
            env,
        )
        assert rc == 0, f"merge-driver failed: {err}"
        md_times = []
        for _ in range(5):
            rc, _, err, ms = run(
                [vepo, "merge-driver", str(base_ts), str(ours_ts), str(theirs_ts), "src/app.ts", "-o", str(out_ts)],
                mdir,
                env,
            )
            assert rc == 0, f"merge-driver failed: {err}"
            md_times.append(ms)
        merged_txt = out_ts.read_text()
        assert "x + 10" in merged_txt and "y + 20" in merged_txt, f"unexpected merge output:\n{merged_txt}"
        metrics["merge_driver_file_ms"] = statistics.median(md_times)

        # -----------------------------------------------------------------
        # 8. P2: Large-Artifact Write Latency (10 MB JSON, 50 MB binary)
        # -----------------------------------------------------------------
        lrepo = root / "repo-large-writes"
        lrepo.mkdir()
        git_init(lrepo, env)
        (lrepo / "README.md").write_text("# large write bench\n")
        git_commit(lrepo, "init", env)
        run([vepo, "init"], lrepo, env)
        rc, _, err, _ = run([vepo, "new", "lw_txt"], lrepo, env)
        assert rc == 0, err
        rc, _, err, _ = run([vepo, "new", "lw_bin"], lrepo, env)
        assert rc == 0, err

        # Build a ~10 MB compressible JSON payload
        record = '{"id":123456,"service":"vepo-worker","status":"ok","tags":["alpha","beta","gamma"],"payload":"abcdefghijklmnopqrstuvwxyz0123456789"}\n'
        repeat_10mb = (10 * 1024 * 1024) // len(record)
        json_body = record * repeat_10mb
        tmp_json = root / "payload_10mb.json"
        txt_times = []
        for i in range(4):
            tmp_json.write_text(f'{{"iter":{i}}}\n' + json_body)
            rc, _, err, ms = run(
                [vepo, "edit", "lw_txt", "data/payload.json", "--file", str(tmp_json)],
                lrepo,
                env,
            )
            assert rc == 0, f"10MB JSON edit failed: {err}"
            if i > 0:  # skip warmup
                txt_times.append(ms)
        metrics["large_write_10mb_text_ms"] = statistics.median(txt_times)
        tmp_json.unlink(missing_ok=True)

        # Build a 50 MB incompressible binary payload
        bin_buf = bytearray(os.urandom(50 * 1024 * 1024))
        tmp_bin = root / "payload_50mb.bin"
        bin_times = []
        for i in range(4):
            bin_buf[0:8] = i.to_bytes(8, "little")
            tmp_bin.write_bytes(bin_buf)
            rc, _, err, ms = run(
                [vepo, "edit", "lw_bin", "assets/blob.bin", "--file", str(tmp_bin)],
                lrepo,
                env,
            )
            assert rc == 0, f"50MB binary edit failed: {err}"
            if i > 0:  # skip warmup
                bin_times.append(ms)
        metrics["large_write_50mb_bin_ms"] = statistics.median(bin_times)
        tmp_bin.unlink(missing_ok=True)
        del bin_buf

        # -----------------------------------------------------------------
        # 9. P2: CAS Compression Ratio on Compressible Text
        # -----------------------------------------------------------------
        crepo = root / "repo-cas-ratio"
        crepo.mkdir()
        git_init(crepo, env)
        (crepo / "README.md").write_text("# cas ratio bench\n")
        git_commit(crepo, "init", env)
        run([vepo, "init"], crepo, env)
        rc, _, err, _ = run([vepo, "new", "cas_txt"], crepo, env)
        assert rc == 0, err
        repeat_2mb = (2 * 1024 * 1024) // len(record)
        txt_2mb = (record * repeat_2mb).encode("utf-8")
        tmp_cas = root / "cas_2mb.json"
        tmp_cas.write_bytes(txt_2mb)
        rc, _, err, _ = run(
            [vepo, "edit", "cas_txt", "data/records.json", "--file", str(tmp_cas)],
            crepo,
            env,
        )
        assert rc == 0, f"cas ratio edit failed: {err}"
        tmp_cas.unlink(missing_ok=True)
        cas_disk_bytes = dir_size_bytes(crepo / ".vepo" / "objects")
        metrics["cas_compression_ratio_text"] = (
            len(txt_2mb) / cas_disk_bytes if cas_disk_bytes > 0 else 0.0
        )

        # -----------------------------------------------------------------
        # 10. P2: GC Reclamation of 20 MB Unreferenced Blobs
        # -----------------------------------------------------------------
        grepo = root / "repo-gc-reclaim"
        grepo.mkdir()
        git_init(grepo, env)
        (grepo / "README.md").write_text("# gc reclaim bench\n")
        git_commit(grepo, "init", env)
        run([vepo, "init"], grepo, env)
        rc, _, err, _ = run([vepo, "new", "gc_ephemeral"], grepo, env)
        assert rc == 0, err
        tmp_gc = root / "gc_chunk_5mb.bin"
        for i in range(4):
            tmp_gc.write_bytes(os.urandom(5 * 1024 * 1024))
            rc, _, err, _ = run(
                [vepo, "edit", "gc_ephemeral", f"blobs/chunk_{i}.bin", "--file", str(tmp_gc)],
                grepo,
                env,
            )
            assert rc == 0, f"gc setup edit {i} failed: {err}"
        tmp_gc.unlink(missing_ok=True)
        objects_dir = grepo / ".vepo" / "objects"
        before_gc_bytes = dir_size_bytes(objects_dir)
        rc, _, err, _ = run([vepo, "drop", "gc_ephemeral"], grepo, env)
        assert rc == 0, f"vepo drop failed: {err}"
        rc, _, err, _ = run([vepo, "gc"], grepo, env)
        assert rc == 0, f"vepo gc failed: {err}"
        after_gc_bytes = dir_size_bytes(objects_dir)
        if before_gc_bytes > 0:
            reclaimed = max(0, before_gc_bytes - after_gc_bytes)
            metrics["gc_reclaim_unreferenced_pct"] = (reclaimed / before_gc_bytes) * 100.0
        else:
            metrics["gc_reclaim_unreferenced_pct"] = 0.0

        # -----------------------------------------------------------------
        # 11. Opt-in `monorepo-real` profile: dirty polyglot host, APFS 4x
        #     physical disk delta, and 2 MiB pnpm-lock.yaml 2-level compose
        # -----------------------------------------------------------------
        if scale_profile == "monorepo-real":
            # 11a. dirty_host_cold_slot_ms: polyglot .ts/.vue/.rb/.yaml fixture
            # with dirty host edits + untracked + ignored files
            mrepo = root / "repo-monorepo-real"
            mrepo.mkdir()
            git_init(mrepo, env)
            (mrepo / ".gitignore").write_text("tmp_ignored/\n*.log\n")
            for p_idx in range(4):
                ts_dir = mrepo / "packages" / f"web-{p_idx}" / "src"
                vue_dir = mrepo / "packages" / f"web-{p_idx}" / "components"
                rb_dir = mrepo / "services" / f"api-{p_idx}" / "app"
                yml_dir = mrepo / "deploy" / f"svc-{p_idx}"
                for d in (ts_dir, vue_dir, rb_dir, yml_dir):
                    d.mkdir(parents=True)
                for f_idx in range(25):
                    (ts_dir / f"mod_{f_idx:02d}.ts").write_text(
                        f"export function compute_{p_idx}_{f_idx}(x: number): number {{\n  return x + {f_idx};\n}}\n"
                    )
                    (vue_dir / f"Card_{f_idx:02d}.vue").write_text(
                        f"<template><div>Card {p_idx}-{f_idx}</div></template>\n"
                        f"<script setup lang=\"ts\">\nexport const cardId_{f_idx} = {f_idx};\n</script>\n"
                    )
                    (rb_dir / f"service_{f_idx:02d}.rb").write_text(
                        f"class Service{p_idx}_{f_idx}\n  def call(x)\n    x + {f_idx}\n  end\nend\n"
                    )
                    (yml_dir / f"config_{f_idx:02d}.yaml").write_text(
                        f"service:\n  name: svc-{p_idx}-{f_idx}\n  replicas: 2\n"
                    )
            git_commit(mrepo, "init: polyglot monorepo fixture", env)
            run([vepo, "init"], mrepo, env)

            # Dirty host edits + untracked + ignored files before cold slot creation
            for p_idx in range(4):
                (mrepo / "packages" / f"web-{p_idx}" / "src" / "mod_00.ts").write_text(
                    f"export function compute_{p_idx}_0(x: number): number {{\n  return x + 999;\n}}\n"
                )
                (mrepo / "packages" / f"web-{p_idx}" / "scratch_untracked.ts").write_text(
                    f"export const scratch_{p_idx} = true;\n"
                )
            (mrepo / "untracked_notes.md").write_text("# local scratch notes\n")
            ignored_dir = mrepo / "tmp_ignored"
            ignored_dir.mkdir(exist_ok=True)
            (ignored_dir / "cache.bin").write_bytes(b"\xab" * (256 * 1024))
            (mrepo / "debug.log").write_text("debug line\n" * 500)

            rc, _, err, _ = run([vepo, "new", "mr0"], mrepo, env)
            assert rc == 0, f"monorepo-real new failed: {err}"
            rc, _, err, dirty_cold_ms = run(
                [vepo, "run", "--no-capture", "mr0", "--", "/usr/bin/true"],
                mrepo,
                env,
            )
            assert rc == 0, f"monorepo-real dirty cold slot failed: {err}"
            metrics["dirty_host_cold_slot_ms"] = dirty_cold_ms

            # 11b. physical_apfs_disk_delta_4x_mb: du -sk physical delta across skeleton dir
            # before/after creating 4 concurrent slots
            apfs_repo = root / "repo-apfs-4x"
            apfs_repo.mkdir()
            git_init(apfs_repo, env)
            chunk_16k = ("export const payload = '" + ("x" * 120) + "';\n") * 110  # ~16 KiB
            apfs_src = apfs_repo / "packages" / "core" / "src"
            apfs_src.mkdir(parents=True)
            for idx in range(256):
                (apfs_src / f"blob_{idx:04d}.ts").write_text(f"// file {idx}\n" + chunk_16k)
            git_commit(apfs_repo, "init: apfs 4x fixture", env)
            run([vepo, "init"], apfs_repo, env)

            skel_dir = Path(env["VEPO_SKELETON_DIR"])
            skel_dir.mkdir(parents=True, exist_ok=True)
            before_kb = physical_disk_kb(skel_dir)
            apfs_slots = [f"apfs_{i}" for i in range(4)]
            try:
                for sname in apfs_slots:
                    rc, _, err, _ = run([vepo, "slot", "create", sname], apfs_repo, env)
                    assert rc == 0, f"apfs slot create {sname} failed: {err}"
                after_kb = physical_disk_kb(skel_dir)
                metrics["physical_apfs_disk_delta_4x_mb"] = max(0, after_kb - before_kb) / 1024.0
            finally:
                for sname in apfs_slots:
                    run([vepo, "slot", "remove", "--no-capture", sname], apfs_repo, env)

            # 11c. lockfile_2level_lift_2mb_ms: 2 MiB pnpm-lock.yaml parallel lift + compose (0 conflicts)
            lk_repo = root / "repo-lockfile-2mb"
            lk_repo.mkdir()
            git_init(lk_repo, env)
            lk_parts = [
                "lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies:\n      pkg-00000:\n        specifier: ^1.0.0\n        version: 1.0.0\n\npackages:\n\n"
            ]
            for i in range(17000):
                lk_parts.append(
                    f"  'pkg-{i:05d}@1.0.0':\n"
                    f"    resolution: {{integrity: sha512-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa{i:05d}==}}\n"
                    f"    engines: {{node: '>=18'}}\n\n"
                )
            lk_base = "".join(lk_parts)
            assert len(lk_base.encode("utf-8")) > 2 * 1024 * 1024, "expected >2 MiB pnpm-lock.yaml"
            (lk_repo / "pnpm-lock.yaml").write_text(lk_base)
            git_commit(lk_repo, "init: 2MB pnpm-lock.yaml", env)
            run([vepo, "init"], lk_repo, env)
            rc, _, err, _ = run([vepo, "new", "lk_a"], lk_repo, env)
            assert rc == 0, err
            rc, _, err, _ = run([vepo, "new", "lk_b"], lk_repo, env)
            assert rc == 0, err

            pkg_a = (
                "  '@acme/alpha@1.0.0':\n"
                "    resolution: {integrity: sha512-alpha111111111111111111111111111111111111==}\n"
                "    engines: {node: '>=18'}\n\n"
            )
            pkg_b = (
                "  '@acme/beta@2.0.0':\n"
                "    resolution: {integrity: sha512-beta2222222222222222222222222222222222222==}\n"
                "    engines: {node: '>=18'}\n\n"
            )
            lk_edit_a = lk_base.replace("  'pkg-02000@1.0.0':", pkg_a + "  'pkg-02000@1.0.0':", 1)
            lk_edit_b = lk_base.replace("  'pkg-10000@1.0.0':", pkg_b + "  'pkg-10000@1.0.0':", 1)
            tmp_lk_a = root / "pnpm-lock-a.yaml"
            tmp_lk_b = root / "pnpm-lock-b.yaml"
            tmp_lk_a.write_text(lk_edit_a)
            tmp_lk_b.write_text(lk_edit_b)
            try:
                t0 = time.perf_counter()
                rc_a, _, err_a, _ = run(
                    [vepo, "edit", "lk_a", "pnpm-lock.yaml", "--file", str(tmp_lk_a)],
                    lk_repo,
                    env,
                )
                assert rc_a == 0, f"2MB pnpm-lock edit a failed: {err_a}"
                rc_b, _, err_b, _ = run(
                    [vepo, "edit", "lk_b", "pnpm-lock.yaml", "--file", str(tmp_lk_b)],
                    lk_repo,
                    env,
                )
                assert rc_b == 0, f"2MB pnpm-lock edit b failed: {err_b}"
                rc_c, _, err_c, _ = run(
                    [vepo, "compose", "lk_a", "lk_b", "--as", "lk_merged", "--fail-on-conflict"],
                    lk_repo,
                    env,
                )
                assert rc_c == 0, f"2MB pnpm-lock compose failed (conflicts or error): {err_c}"
                metrics["lockfile_2level_lift_2mb_ms"] = (time.perf_counter() - t0) * 1000.0

                rc_r, out_r, err_r, _ = run(
                    [vepo, "read", "lk_merged", "pnpm-lock.yaml"],
                    lk_repo,
                    env,
                )
                assert rc_r == 0, f"2MB pnpm-lock read merged failed: {err_r}"
                assert "@acme/alpha@1.0.0" in out_r and "@acme/beta@2.0.0" in out_r, (
                    "composed 2MB pnpm-lock.yaml missing one of the parallel package additions"
                )
            finally:
                tmp_lk_a.unlink(missing_ok=True)
                tmp_lk_b.unlink(missing_ok=True)

    return metrics


def main() -> int:
    ap = argparse.ArgumentParser(description="vepo closed-loop performance gate")
    ap.add_argument("--vepo", default=default_vepo_bin())
    ap.add_argument("--scale-files", type=int, default=None, help="Override synthetic fixture file count (default: profile value, 3000 for standard)")
    ap.add_argument(
        "--scale-profile",
        choices=sorted(SCALE_PROFILES.keys()),
        default="standard",
        help="Opt-in scale profile scaffold (standard=3000, large=10000, monorepo=25000, monorepo-real=3000+real; standard budgets unchanged)",
    )
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--save-baseline", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".notes/perf")
    args = ap.parse_args()

    scale_files = args.scale_files if args.scale_files is not None else SCALE_PROFILES[args.scale_profile]
    if args.scale_profile != "standard":
        print(
            f"NOTE: Running opt-in --scale-profile={args.scale_profile} scaffold (files={scale_files}); "
            "standard target budgets are unchanged.",
            file=sys.stderr,
        )

    _, sha, _, _ = run(["git", "rev-parse", "--short", "HEAD"], REPO_ROOT, os.environ.copy())
    print(f"=== vepo Performance Gate (bin={args.vepo}, commit={sha.strip()}, files={scale_files}, profile={args.scale_profile}) ===")
    run_meta: dict[str, Any] = {}
    metrics = run_benchmarks(
        args.vepo,
        scale_files,
        run_meta=run_meta,
        scale_profile=args.scale_profile,
    )

    base_metrics: dict[str, float] = {}
    if args.baseline:
        if args.baseline.is_file():
            base_metrics = json.loads(args.baseline.read_text()).get("metrics", {})
        else:
            print(f"WARNING: --baseline file not found: {args.baseline}", file=sys.stderr)

    passed = 0
    failed = 0
    print(f"\n{'Metric':<29} {'Measured':>10} {'Target':>12} {'Status':>8} {'vs Base':>10}")
    print("=" * 73)
    print("\n[P0] Critical UX & Correctness Gates (enforced by cargo test --workspace)")
    print("-" * 73)
    for gate_key, desc in P0_CORRECTNESS_GATES:
        print(f"{gate_key:<29} {'(test)':>10} {'GATE':>12} {'CHECK':>8}   {desc}")

    for prio, title, items in PRIORITY_GROUPS:
        print(f"\n[{prio}] {title}")
        print("-" * 73)
        for k, target in items:
            unit = metric_unit(k)
            higher = k in HIGHER_IS_BETTER
            cmp_sym = ">=" if higher else "<="
            tgt_str = f"{cmp_sym}{target:>6.2f} {unit:<2}"
            if k not in metrics:
                failed += 1
                print(f"{k:<29} {'MISSING':>10} {tgt_str:>12} {'FAIL':>8} {'–':>10}")
                continue
            val = metrics[k]
            ok = (val >= target) if higher else (val <= target)
            if ok:
                passed += 1
            else:
                failed += 1
            b_str = "–"
            if k in base_metrics and base_metrics[k] > 0:
                pct = ((val - base_metrics[k]) / base_metrics[k]) * 100.0
                b_str = f"{pct:+.1f}%"
            st = "PASS" if ok else "FAIL"
            print(f"{k:<29} {val:>7.2f} {unit:<2} {tgt_str:>12} {st:>8} {b_str:>10}")

    if args.scale_profile == "monorepo-real":
        print("\n[monorepo-real] Realistic Monorepo Workload Telemetry")
        print("-" * 73)
        for k, desc in MONOREPO_REAL_METRICS:
            unit = metric_unit(k)
            val = metrics.get(k, 0.0)
            b_str = "–"
            if k in base_metrics and base_metrics[k] > 0:
                pct = ((val - base_metrics[k]) / base_metrics[k]) * 100.0
                b_str = f"{pct:+.1f}%"
            print(f"{k:<29} {val:>7.2f} {unit:<2} {'INFO':>12} {'MEAS':>8} {b_str:>10}  {desc}")

    resolved_vepo = str(Path(args.vepo).resolve()) if Path(args.vepo).exists() else args.vepo
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "git_sha": sha.strip(),
        "platform": f"{platform.system()} {platform.machine()}",
        "passed": passed,
        "total": len(TARGETS),
        "metrics": {k: round(v, 3) for k, v in metrics.items()},
        "targets": TARGETS,
        "metadata": {
            "vepo_bin": resolved_vepo,
            "vepo_bin_sha256": file_sha256(args.vepo),
            "scale_profile": args.scale_profile,
            **run_meta,
        },
        "load": bench_guard.record(),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "latest.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.save_baseline:
        args.save_baseline.parent.mkdir(parents=True, exist_ok=True)
        args.save_baseline.write_text(json.dumps(report, indent=2) + "\n")

    print(f"\n=== Perf Gate: {passed}/{len(TARGETS)} targets hit ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("perf_gate", main))
