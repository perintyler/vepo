#!/usr/bin/env python3
"""
vepo Closed-Loop Performance Gate (`scripts/perf_gate.py`).

Measures all 18 best-in-class targets documented in `docs/PERFORMANCE_TARGETS.md`
against a release `vepo` binary on isolated temp repositories, compares against
target budgets and optional baseline JSON, and exits non-zero if any target fails.

Usage:
  python3 scripts/perf_gate.py
  python3 scripts/perf_gate.py --save-baseline .notes/perf/baseline.json
  python3 scripts/perf_gate.py --baseline .notes/perf/baseline.json
"""

from __future__ import annotations

import argparse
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


REPO_ROOT = Path(__file__).resolve().parent.parent

TARGETS: dict[str, float] = {
    "mcp_read_ms": 0.30,
    "mcp_edit_ms": 0.80,
    "mcp_grep_ms": 0.50,
    "mcp_compose_ms": 0.50,
    "cli_edit_ts_ms": 12.0,
    "cli_grep_3k_warm_ms": 12.0,
    "cli_grep_3k_scoped_ms": 12.0,
    "spawn_4_agents_ms": 60.0,
    "cold_slot_3k_ms": 400.0,
    "warm_slot_3k_ms": 45.0,
    "rollforward_3k_5f_ms": 60.0,
    "rollforward_3k_all_ms": 350.0,
    "lease_exec_cli_3k_ms": 28.0,
    "lease_exec_nocap_3k_ms": 25.0,
    "slot_sync_clean_ms": 15.0,
    "queue_bisect_3d_ms": 350.0,
    "disk_100d_500e_mb": 4.0,
    "rss_grep_3k_mb": 35.0,
}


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


def dir_size_mb(path: Path) -> float:
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total / (1024.0 * 1024.0)


def run_benchmarks(vepo: str, scale_files: int) -> dict[str, float]:
    metrics: dict[str, float] = {}
    with tempfile.TemporaryDirectory(prefix="vepo-perf-gate-") as td:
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
        metrics["cli_grep_3k_warm_ms"] = statistics.median(g_warm)
        metrics["cli_grep_3k_scoped_ms"] = statistics.median(g_scoped)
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

        # Persistent MCP benchmarks (read, edit, grep, compose)
        run(
            [vepo, "edit", "a2", "packages/pkg-0/src/mod_0001.ts", "--stdin"],
            repo, env,
            stdin_data="export function fn_0_1(x: number): number {\n  return x + 999;\n}\n",
        )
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
            m_read, m_edit, m_grep, m_comp = [], [], [], []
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
            for _ in range(10):
                _, ms = mcp_call(proc, req_id, "vepo_compose", {"deltas": ["a1", "a2"], "as": "mc"})
                req_id += 1
                m_comp.append(ms)
            metrics["mcp_read_ms"] = statistics.median(m_read)
            metrics["mcp_edit_ms"] = statistics.median(m_edit)
            metrics["mcp_grep_ms"] = statistics.median(m_grep)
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
        rc, _, err, q_ms = run(
            [vepo, "queue", "--land", "qa", "qb", "qc", "--", "python3", "test_calc.py"],
            qrepo, env,
        )
        assert rc == 0, err
        metrics["queue_bisect_3d_ms"] = q_ms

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

    return metrics


def main() -> int:
    ap = argparse.ArgumentParser(description="vepo closed-loop performance gate")
    ap.add_argument("--vepo", default=default_vepo_bin())
    ap.add_argument("--scale-files", type=int, default=3000)
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--save-baseline", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".notes/perf")
    args = ap.parse_args()

    _, sha, _, _ = run(["git", "rev-parse", "--short", "HEAD"], REPO_ROOT, os.environ.copy())
    print(f"=== vepo Performance Gate (bin={args.vepo}, commit={sha.strip()}, files={args.scale_files}) ===")
    metrics = run_benchmarks(args.vepo, args.scale_files)

    base_metrics: dict[str, float] = {}
    if args.baseline and args.baseline.is_file():
        base_metrics = json.loads(args.baseline.read_text()).get("metrics", {})

    passed = 0
    failed = 0
    print(f"\n{'Metric':<26} {'Measured':>10} {'Target':>10} {'Status':>8} {'vs Base':>10}")
    print("-" * 68)
    for k, target in TARGETS.items():
        unit = "MB" if k.endswith("_mb") else "ms"
        if k not in metrics:
            failed += 1
            print(f"{k:<26} {'MISSING':>10} {target:>7.2f} {unit:<2} {'FAIL':>8} {'–':>10}")
            continue
        val = metrics[k]
        ok = val <= target
        if ok:
            passed += 1
        else:
            failed += 1
        b_str = "–"
        if k in base_metrics and base_metrics[k] > 0:
            pct = ((val - base_metrics[k]) / base_metrics[k]) * 100.0
            b_str = f"{pct:+.1f}%"
        st = "PASS" if ok else "FAIL"
        print(f"{k:<26} {val:>7.2f} {unit:<2} {target:>7.2f} {unit:<2} {st:>8} {b_str:>10}")

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "git_sha": sha.strip(),
        "platform": f"{platform.system()} {platform.machine()}",
        "passed": passed,
        "total": len(TARGETS),
        "metrics": {k: round(v, 3) for k, v in metrics.items()},
        "targets": TARGETS,
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "latest.json").write_text(json.dumps(report, indent=2) + "\n")
    if args.save_baseline:
        args.save_baseline.parent.mkdir(parents=True, exist_ok=True)
        args.save_baseline.write_text(json.dumps(report, indent=2) + "\n")

    print(f"\n=== Perf Gate: {passed}/{len(TARGETS)} targets hit ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
