#!/usr/bin/env python3
"""
Vepo Closed-Loop Coding Simulation QA Pipeline (Pipelines A-D).

Runs four generalized, real-world engineering workloads against a `vepo` binary
in isolated temporary repositories, validates correctness + isolation + latency
+ disk-hygiene invariants, and emits a Markdown + JSON Scorecard with baseline
diffing and automated friction flags.

Usage:
    python3 scripts/qa_pipeline.py --vepo ./target/release/vepo
    python3 scripts/qa_pipeline.py --vepo ./target/release/vepo --pipelines A,B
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
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
from queue_land import queue_then_land  # noqa: E402


BUDGETS_MS = {
    "a_warm_mount_ms": 200.0,
    "b_mcp_batch_edit_ms": 150.0,
    "c_cargo_warm_ms": 4000.0,
    "c_5k_cold_ms": 3500.0,
    "c_5k_lease_cat_ms": 120.0,
    "c_5k_mcp_lease_run_ms": 80.0,
    "c_5k_wave4_ms": 300.0,
    "c_5k_grep_broad_miss_ms": 40.0,
    "c_5k_grep_scoped_miss_ms": 40.0,
    "c_5k_export_32_ms": 500.0,
    "c_pyc_peak_rss_mb": 40.0,
}


@dataclass
class CheckResult:
    pipeline: str
    name: str
    passed: bool
    duration_ms: float
    detail: str = ""
    friction: list[str] = field(default_factory=list)


def run(
    cmd: list[str],
    cwd: Path,
    stdin_data: str | None = None,
    env: dict[str, str] | None = None,
    timeout: float = 120.0,
) -> tuple[int, str, str, float]:
    full_env = os.environ.copy()
    if env:
        for k, v in env.items():
            if v is None:
                full_env.pop(k, None)
            else:
                full_env[k] = v
    t0 = time.perf_counter()
    p = subprocess.run(
        cmd,
        cwd=str(cwd),
        input=stdin_data,
        text=True,
        capture_output=True,
        env=full_env,
        timeout=timeout,
    )
    dt_ms = (time.perf_counter() - t0) * 1000.0
    return p.returncode, p.stdout, p.stderr, dt_ms


def git_init(repo: Path) -> None:
    run(["git", "init", "-b", "main"], repo)
    run(["git", "config", "user.email", "qa@vepo.local"], repo)
    run(["git", "config", "user.name", "Vepo QA"], repo)


def git_commit_all(repo: Path, msg: str) -> str:
    run(["git", "add", "-A"], repo)
    rc, _, err, _ = run(["git", "commit", "-m", msg], repo)
    if rc != 0:
        raise RuntimeError(f"git commit failed: {err}")
    _, out, _, _ = run(["git", "rev-parse", "HEAD"], repo)
    return out.strip()


def host_is_clean(repo: Path) -> tuple[bool, str]:
    _, out, _, _ = run(["git", "status", "--porcelain"], repo)
    return (out.strip() == "", out.strip())


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def dir_size_mb(path: Path) -> float:
    if not path.exists():
        return 0.0
    total = 0
    for root, _, files in os.walk(path, followlinks=False):
        for f in files:
            fp = Path(root) / f
            try:
                if not fp.is_symlink():
                    total += fp.stat().st_size
            except OSError:
                pass
    return total / (1024.0 * 1024.0)


def parse_vepo_metric(stderr: str, key: str) -> float | None:
    for tok in stderr.split():
        if tok.startswith(f"{key}=") and tok.endswith("ms"):
            try:
                return float(tok[len(key) + 1 : -2])
            except ValueError:
                pass
    return None


# ---------------------------------------------------------------------------
# Pipeline A: Monorepo Multi-Wave, --keep-artifacts, Missing WS node_modules,
#             Multi-round export --append, Live serve HMR
# ---------------------------------------------------------------------------
def run_pipeline_a(vepo: str, metrics: dict[str, float]) -> list[CheckResult]:
    results: list[CheckResult] = []
    has_node = shutil.which("node") is not None

    with tempfile.TemporaryDirectory(prefix="vepo-qa-a-") as td:
        repo = Path(td)
        git_init(repo)

        (repo / "packages/sdk/src").mkdir(parents=True)
        (repo / "packages/api").mkdir(parents=True)
        (repo / "packages/web").mkdir(parents=True)
        (repo / "node_modules/fake-lib").mkdir(parents=True)
        (repo / "packages/sdk/node_modules").mkdir(parents=True)

        (repo / ".gitignore").write_text("node_modules/\n**/node_modules/\n**/dist/\n")
        (repo / "pnpm-workspace.yaml").write_text("packages:\n  - 'packages/*'\n")
        (repo / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\nimporters:\n  packages/sdk: {}\n")
        (repo / "package.json").write_text(json.dumps({"name": "qa-mono", "private": True}, indent=2) + "\n")
        (repo / "packages/sdk/package.json").write_text(
            json.dumps({"name": "@qa/sdk", "dependencies": {"fake-lib": "1.0.0"}}, indent=2) + "\n"
        )
        (repo / "packages/sdk/src/index.mjs").write_text("export const version = 'v1';\n")
        (repo / "packages/api/test.mjs").write_text(
            "import { version } from '../sdk/dist/index.mjs';\n"
            "if (!version) process.exit(1);\n"
            "console.log('API_SEES=' + version);\n"
        )
        (repo / "packages/web/server.mjs").write_text(
            "import http from 'node:http';\n"
            "import fs from 'node:fs';\n"
            "const port = Number(process.env.PORT || 3000);\n"
            "http.createServer((_req, res) => {\n"
            "  res.end(fs.readFileSync('packages/web/msg.txt', 'utf8').trim());\n"
            "}).listen(port, '127.0.0.1');\n"
        )
        (repo / "packages/web/msg.txt").write_text("hello-v1\n")
        (repo / "node_modules/fake-lib/index.js").write_text("module.exports = 1;\n")
        # Declarative setup_cmd that populates any missing workspace package node_modules
        (repo / "vepo.toml").write_text(
            'setup_cmd = "mkdir -p packages/new-pkg/node_modules/dep && echo ok > packages/new-pkg/node_modules/dep/index.js"\n'
            'preview_cmd = "echo PREVIEW_READY"\n'
        )
        c1 = git_commit_all(repo, "C1: initial monorepo")

        run([vepo, "init"], repo)
        run([vepo, "new", "wave1-feat"], repo)

        # A1: Multi-wave --base anchoring + missing workspace node_modules auto-setup
        t0 = time.perf_counter()
        friction: list[str] = []
        (repo / "packages/new-pkg").mkdir(parents=True)
        (repo / "packages/new-pkg/package.json").write_text(
            json.dumps({"name": "@qa/new-pkg", "dependencies": {"dep": "1.0.0"}}, indent=2) + "\n"
        )
        # Note: deliberately DO NOT create host packages/new-pkg/node_modules!
        c2 = git_commit_all(repo, "C2: merge newly-added workspace package")
        rc_new, _, err_new, _ = run([vepo, "new", "wave2-feat", "--base", c2], repo)
        rc_w2, out_w2, err_w2, _ = run(
            [vepo, "run", "--no-capture", "wave2-feat", "--", "cat", "packages/new-pkg/node_modules/dep/index.js"],
            repo,
        )
        ok_a1 = rc_new == 0 and rc_w2 == 0 and out_w2.strip() == "ok" and not (repo / "packages/new-pkg/node_modules").exists()
        if not ok_a1:
            friction.append(f"A1 failed: rc_new={rc_new} rc_w2={rc_w2} out={out_w2!r} err={err_w2.strip()!r}")
        results.append(CheckResult("A", "multi_wave_base_and_missing_ws_node_modules", ok_a1, (time.perf_counter() - t0) * 1000, f"C1={c1[:7]} C2={c2[:7]}", friction))

        # A2: --no-capture --keep-artifacts persists dist/ across runs with lifted=0
        t0 = time.perf_counter()
        friction = []
        run([vepo, "edit", "wave1-feat", "packages/sdk/src/index.mjs", "--stdin"], repo, stdin_data="export const version = 'v2-wave1';\n")
        rc_b, _, err_b, _ = run(
            [
                vepo, "run", "--no-capture", "--keep-artifacts", "wave1-feat", "--",
                "sh", "-c", "mkdir -p packages/sdk/dist && cp packages/sdk/src/index.mjs packages/sdk/dist/index.mjs && echo stray > stray_untracked.txt",
            ],
            repo,
        )
        if "lifted=0" not in err_b:
            friction.append(f"--no-capture --keep-artifacts did not report lifted=0: {err_b.strip()}")
        if has_node:
            rc_t, out_t, err_t, _ = run(
                [vepo, "run", "--no-capture", "wave1-feat", "--", "node", "packages/api/test.mjs"],
                repo,
            )
            warm_ms = parse_vepo_metric(err_t, "mount")
            if warm_ms is not None:
                metrics["a_warm_mount_ms"] = warm_ms
            ok_a2 = rc_b == 0 and rc_t == 0 and "API_SEES=v2-wave1" in out_t and "lifted=0" in err_b
            # Verify stray_untracked.txt was NOT lifted into wave1-feat
            rc_stray, _, _, _ = run([vepo, "read", "wave1-feat", "stray_untracked.txt"], repo)
            if rc_stray == 0:
                ok_a2 = False
                friction.append("stray source write leaked into Delta under --no-capture --keep-artifacts!")
        else:
            ok_a2 = rc_b == 0 and "lifted=0" in err_b
        results.append(CheckResult("A", "no_capture_keep_artifacts_and_zero_leak", ok_a2, (time.perf_counter() - t0) * 1000, f"warm_mount={metrics.get('a_warm_mount_ms', -1)}ms", friction))

        # A3: Multi-round vepo export --append --push (zero force-push, linear history, bare remote push)
        t0 = time.perf_counter()
        friction = []
        bare = repo.parent / f"{repo.name}-origin.git"
        run(["git", "init", "--bare", str(bare)], repo)
        run(["git", "remote", "add", "origin", str(bare)], repo)
        rc_e1, _, err_e1, _ = run([vepo, "export", "wave1-feat", "--branch", "pr/wave1", "--push", "-m", "round 1"], repo)
        run([vepo, "edit", "wave1-feat", "packages/sdk/src/index.mjs", "--stdin"], repo, stdin_data="export const version = 'v2-round2';\n")
        rc_e2, _, err_e2, _ = run([vepo, "export", "wave1-feat", "--branch", "pr/wave1", "--append", "--push", "-m", "round 2"], repo)
        _, cnt_out, _, _ = run(["git", "rev-list", "--count", f"{c1}..pr/wave1"], repo)
        rc_rem, rem_sha, _, _ = run(["git", "--git-dir", str(bare), "rev-parse", "refs/heads/pr/wave1"], repo)
        clean, dirty_msg = host_is_clean(repo)
        ok_a3 = rc_e1 == 0 and rc_e2 == 0 and rc_rem == 0 and len(rem_sha.strip()) == 40 and cnt_out.strip() == "2" and clean
        if not ok_a3:
            friction.append(f"A3 failed: rc1={rc_e1} rc2={rc_e2} rem={rc_rem} commits={cnt_out.strip()} clean={clean} {err_e1} {err_e2} {dirty_msg}")
        shutil.rmtree(bare, ignore_errors=True)
        results.append(CheckResult("A", "multi_round_export_append_and_push", ok_a3, (time.perf_counter() - t0) * 1000, f"commits={cnt_out.strip()} pushed=ok", friction))

        # A4: Live vepo serve HMR
        if has_node:
            t0 = time.perf_counter()
            friction = []
            port = free_port()
            srv = subprocess.Popen(
                [vepo, "serve", "wave1-feat", "--port", str(port), "--poll-ms", "40", "--", "node", "packages/web/server.mjs"],
                cwd=str(repo),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                def wait_body(expected: str, timeout_s: float = 5.0) -> str:
                    dl = time.time() + timeout_s
                    last = ""
                    while time.time() < dl:
                        try:
                            with urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=0.5) as resp:
                                last = resp.read().decode().strip()
                                if last == expected:
                                    return last
                        except Exception:
                            pass
                        time.sleep(0.05)
                    return last

                b1 = wait_body("hello-v1")
                run([vepo, "edit", "wave1-feat", "packages/web/msg.txt", "--stdin"], repo, stdin_data="hello-v2-live\n")
                b2 = wait_body("hello-v2-live")
                ok_a4 = b1 == "hello-v1" and b2 == "hello-v2-live"
                if not ok_a4:
                    friction.append(f"vepo serve HMR mismatch: b1={b1!r} b2={b2!r}")
            finally:
                srv.terminate()
                try:
                    srv.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    srv.kill()
            results.append(CheckResult("A", "live_serve_hmr_sync", ok_a4, (time.perf_counter() - t0) * 1000, f"port={port}", friction))

    return results


# ---------------------------------------------------------------------------
# Pipeline B: 4-Agent MCP + LCA Sibling Revert + Per-Specifier Imports +
#             Speculative Land Queue Bisection + op log / undo
# ---------------------------------------------------------------------------
def run_pipeline_b(vepo: str, metrics: dict[str, float]) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-qa-b-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "src").mkdir()
        (repo / "src/flag.ts").write_text("export const FLAG = 'off';\n")
        (repo / "src/imports.ts").write_text("import { a } from './mod';\nexport const x = a;\n")
        (repo / "src/mod.ts").write_text("export const a = 1;\nexport const b = 2;\nexport const c = 3;\n")
        (repo / "src/shared.ts").write_text("export function add(a: number, b: number) {\n  return a + b;\n}\n")
        git_commit_all(repo, "initial")

        run([vepo, "init"], repo)

        # Spawn persistent MCP server
        mcp = subprocess.Popen(
            [vepo, "mcp"],
            cwd=str(repo),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        req_id = 0

        def mcp_call(tool: str, arguments: dict[str, Any]) -> tuple[bool, Any, float]:
            nonlocal req_id
            req_id += 1
            payload = json.dumps({"jsonrpc": "2.0", "id": req_id, "method": "tools/call", "params": {"name": tool, "arguments": arguments}})
            t0 = time.perf_counter()
            assert mcp.stdin and mcp.stdout
            mcp.stdin.write(payload + "\n")
            mcp.stdin.flush()
            line = mcp.stdout.readline()
            dt = (time.perf_counter() - t0) * 1000.0
            resp = json.loads(line)
            is_err = bool(resp.get("result", {}).get("isError", False))
            txt = resp.get("result", {}).get("content", [{}])[0].get("text", "{}")
            try:
                parsed = json.loads(txt)
            except json.JSONDecodeError:
                parsed = {"text": txt}
            return is_err, parsed, dt

        try:
            # B1: MCP read digest CAS + STALE_READ + atomic vepo_batch_edit
            t0 = time.perf_counter()
            friction: list[str] = []
            mcp_call("vepo_delta_create", {"name": "parent-d"})
            err_r, r_read, _ = mcp_call("vepo_read", {"delta": "parent-d", "path": "src/flag.ts"})
            orig_digest = r_read.get("digest", "")
            mcp_call("vepo_edit", {"delta": "parent-d", "path": "src/flag.ts", "replace": "'off'", "with": "'on'"})
            err_stale, r_stale, _ = mcp_call(
                "vepo_batch_edit",
                {"delta": "parent-d", "edits": [{"path": "src/flag.ts", "content": "stale\n", "expected_digest": orig_digest}]},
            )
            err_batch, r_batch, batch_ms = mcp_call(
                "vepo_batch_edit",
                {
                    "delta": "parent-d",
                    "edits": [
                        {"path": "src/extra1.ts", "content": "export const e1 = 1;\n"},
                        {"path": "src/extra2.ts", "content": "export const e2 = 2;\n"},
                    ],
                },
            )
            metrics["b_mcp_batch_edit_ms"] = batch_ms
            ok_b1 = (not err_r) and len(orig_digest) == 64 and err_stale and "STALE_READ" in str(r_stale) and (not err_batch) and r_batch.get("edits_applied") == 2
            if not ok_b1:
                friction.append(f"B1 MCP CAS/batch failed: stale={r_stale} batch={r_batch}")
            results.append(CheckResult("B", "mcp_digest_cas_and_atomic_batch_edit", ok_b1, (time.perf_counter() - t0) * 1000, f"batch={batch_ms:.1f}ms", friction))

            # B2: Sibling LCA revert symmetry + per-specifier import merge (both orders!)
            t0 = time.perf_counter()
            friction = []
            mcp_call("vepo_delta_create", {"name": "alice", "from": "parent-d"})
            mcp_call("vepo_delta_create", {"name": "bob", "from": "parent-d"})
            # Alice reverts flag back to 'off' and adds import `b`
            mcp_call(
                "vepo_batch_edit",
                {
                    "delta": "alice",
                    "edits": [
                        {"path": "src/flag.ts", "replace": "'on'", "with": "'off'"},
                        {"path": "src/imports.ts", "replace": "import { a } from './mod';", "with": "import { a, b } from './mod';"},
                    ],
                },
            )
            # Bob adds an unrelated file and adds import `c`
            mcp_call(
                "vepo_batch_edit",
                {
                    "delta": "bob",
                    "edits": [
                        {"path": "src/bob.ts", "content": "export const bob = true;\n"},
                        {"path": "src/imports.ts", "replace": "import { a } from './mod';", "with": "import { a, c } from './mod';"},
                    ],
                },
            )
            _, ab, _ = mcp_call("vepo_compose", {"deltas": ["alice", "bob"], "as_ref": "ab"})
            _, ba, _ = mcp_call("vepo_compose", {"deltas": ["bob", "alice"], "as_ref": "ba"})
            _, ab_flag, _ = mcp_call("vepo_read", {"delta": "ab", "path": "src/flag.ts"})
            _, ba_flag, _ = mcp_call("vepo_read", {"delta": "ba", "path": "src/flag.ts"})
            _, ab_imp, _ = mcp_call("vepo_read", {"delta": "ab", "path": "src/imports.ts"})
            ok_b2 = (
                ab.get("clean") is True
                and ba.get("clean") is True
                and "'off'" in ab_flag.get("content", "")
                and "'off'" in ba_flag.get("content", "")
                and "b" in ab_imp.get("content", "")
                and "c" in ab_imp.get("content", "")
            )
            if not ok_b2:
                friction.append(f"B2 LCA/import symmetry failed: ab={ab} ba={ba} flag={ab_flag} imp={ab_imp}")
            results.append(CheckResult("B", "lca_sibling_revert_and_per_specifier_imports", ok_b2, (time.perf_counter() - t0) * 1000, "clean=true both orders", friction))

            # B3: Speculative Land Queue with BOTH solo-failure AND A+B semantic incompatibility bisection (via trailing `-- <cmd>`) + op log undo
            t0 = time.perf_counter()
            friction = []
            mcp_call("vepo_delta_create", {"name": "q-good1"})
            mcp_call("vepo_delta_create", {"name": "q-bad"})
            mcp_call("vepo_delta_create", {"name": "q-incompat"})
            mcp_call("vepo_edit", {"delta": "q-good1", "path": "src/g1.ts", "content": "export const g1 = 1;\n"})
            mcp_call("vepo_edit", {"delta": "q-bad", "path": "src/bad.ts", "content": "BROKEN_MARKER\n"})
            # q-incompat passes solo, q-good1 passes solo, but BOTH together fail the semantic invariant!
            mcp_call("vepo_edit", {"delta": "q-incompat", "path": "src/incompat.ts", "content": "export const inc = 1;\n"})
        finally:
            if mcp.stdin:
                mcp.stdin.close()
            mcp.wait(timeout=5)

        # `vepo queue --land` is unavailable (exit 6): queue-check, then land the accepted set.
        ql = queue_then_land(
            vepo, ["q-good1", "q-bad", "q-incompat"],
            ["sh", "-c", "test ! -f src/bad.ts && ! (test -f src/g1.ts && test -f src/incompat.ts)"],
            repo, delete=True,
        )
        rc_q, err_q = ql.rc, f"[{ql.stage}] {ql.stderr}"
        q_json = ql.report
        accepted = q_json.get("accepted", [])
        solo_failed = q_json.get("solo_failed", [])
        incompat = [x.get("delta") if isinstance(x, dict) else x for x in q_json.get("incompatible", [])]
        landed_oid = ql.landed_oid
        # Verify op log + undo on a fresh drop
        run([vepo, "new", "undo-me"], repo)
        run([vepo, "drop", "undo-me"], repo)
        rc_undo, _, err_undo, _ = run([vepo, "undo"], repo)
        rc_read_undo, _, _, _ = run([vepo, "read", "undo-me", "src/flag.ts"], repo)
        ok_b3 = (
            rc_q == 0
            and accepted == ["q-good1"]
            and "q-bad" in solo_failed
            and "q-incompat" in incompat
            and bool(landed_oid)
            and rc_undo == 0
            and rc_read_undo == 0
        )
        if not ok_b3:
            friction.append(f"B3 queue/undo failed: rc_q={rc_q} accepted={accepted} solo_failed={solo_failed} incompat={incompat} landed_oid={landed_oid} err_q={err_q.strip()} undo={rc_undo}/{rc_read_undo} {err_undo}")
        results.append(CheckResult("B", "speculative_land_queue_bisection_and_op_undo", ok_b3, (time.perf_counter() - t0) * 1000, f"accepted={accepted} solo_failed={solo_failed} incompat={incompat}", friction))

    return results


# ---------------------------------------------------------------------------
# Pipeline C: Rust Warm CARGO_TARGET_DIR, Python Editable Isolation,
#             5,000-File Scale + Lease + Indexed Grep + Disk Reclamation
# ---------------------------------------------------------------------------
def run_pipeline_c(vepo: str, metrics: dict[str, float]) -> list[CheckResult]:
    results: list[CheckResult] = []
    has_cargo = shutil.which("cargo") is not None
    has_py = shutil.which("python3") is not None

    # C1: Rust Cargo workspace warm CARGO_TARGET_DIR across HEAD advances
    if has_cargo:
        with tempfile.TemporaryDirectory(prefix="vepo-qa-c1-") as td:
            repo = Path(td)
            git_init(repo)
            (repo / "src").mkdir()
            (repo / "Cargo.toml").write_text('[package]\nname = "qa_rust_demo"\nversion = "0.1.0"\nedition = "2021"\n')
            (repo / "src/lib.rs").write_text("pub fn add(a: i32, b: i32) -> i32 { a + b }\n#[test] fn t() { assert_eq!(add(2, 2), 4); }\n")
            git_commit_all(repo, "C1 rust")
            run([vepo, "init"], repo)
            run([vepo, "new", "r1"], repo)

            t0 = time.perf_counter()
            friction: list[str] = []
            # Cold compile on C1
            rc1, _, err1, _ = run([vepo, "run", "--no-capture", "r1", "--", "cargo", "test", "--quiet"], repo, env={"CARGO_TARGET_DIR": None})
            # Advance HEAD to C2 (brand-new base_oid!)
            (repo / "README.md").write_text("v2\n")
            git_commit_all(repo, "C2 bump")
            run([vepo, "new", "r2"], repo)
            # Warm compile on C2 using persistent per-slot CARGO_TARGET_DIR!
            rc2, _, err2, warm_cargo_ms = run([vepo, "run", "--no-capture", "r2", "--", "cargo", "test", "--quiet"], repo, env={"CARGO_TARGET_DIR": None})
            metrics["c_cargo_warm_ms"] = warm_cargo_ms
            ok_c1 = rc1 == 0 and rc2 == 0 and not (repo / "target").exists()
            if not ok_c1:
                friction.append(f"C1 cargo failed: rc1={rc1} rc2={rc2} host_target={(repo / 'target').exists()} err2={err2.strip()}")
            results.append(CheckResult("C", "rust_warm_cargo_target_dir_across_commits", ok_c1, (time.perf_counter() - t0) * 1000, f"warm_cargo={warm_cargo_ms:.0f}ms", friction))

    # C2: Python editable-install parallel isolation + .pyc filtering
    if has_py:
        with tempfile.TemporaryDirectory(prefix="vepo-qa-c2-") as td:
            repo = Path(td)
            git_init(repo)
            (repo / "src/mypkg").mkdir(parents=True)
            (repo / "pyproject.toml").write_text('[project]\nname = "mypkg"\nversion = "0.1.0"\n')
            (repo / "src/mypkg/__init__.py").write_text("VAL = 'base'\n")
            git_commit_all(repo, "C1 py")
            run([vepo, "init"], repo)
            run([vepo, "new", "py-a"], repo)
            run([vepo, "new", "py-b"], repo)
            run([vepo, "edit", "py-a", "src/mypkg/__init__.py", "--stdin"], repo, stdin_data="VAL = 'slot-A'\n")
            run([vepo, "edit", "py-b", "src/mypkg/__init__.py", "--stdin"], repo, stdin_data="VAL = 'slot-B'\n")

            t0 = time.perf_counter()
            friction = []
            # Pass host `src/` in PYTHONPATH to simulate a host `.venv` editable install
            host_src = str(repo / "src")
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
                fa = ex.submit(run, [vepo, "run", "--no-capture", "py-a", "--", "python3", "-c", "import mypkg; print(mypkg.VAL)"], repo, None, {"PYTHONPATH": host_src})
                fb = ex.submit(run, [vepo, "run", "--no-capture", "py-b", "--", "python3", "-c", "import mypkg; print(mypkg.VAL)"], repo, None, {"PYTHONPATH": host_src})
                rca, outa, erra, _ = fa.result()
                rcb, outb, errb, _ = fb.result()
            ok_c2 = rca == 0 and rcb == 0 and outa.strip() == "slot-A" and outb.strip() == "slot-B" and "lifted=0" in erra and "lifted=0" in errb
            if not ok_c2:
                friction.append(f"C2 python isolation failed: A={outa.strip()!r} B={outb.strip()!r} {erra} {errb}")
            results.append(CheckResult("C", "python_parallel_editable_isolation", ok_c2, (time.perf_counter() - t0) * 1000, f"A={outa.strip()} B={outb.strip()}", friction))

    # C3: 5,000-file Scale + Lease + Indexed Broad Grep + Export 32 + Disk Hygiene
    with tempfile.TemporaryDirectory(prefix="vepo-qa-c3-") as td:
        repo = Path(td)
        git_init(repo)
        for d in range(50):
            sub = repo / f"pkg_{d:02d}"
            sub.mkdir()
            for f in range(100):
                (sub / f"mod_{f:03d}.ts").write_text(f"export function fn_{d}_{f}(x: number): number {{ return x + {d * 100 + f}; }}\n")
        git_commit_all(repo, "5000 tracked TS files")
        run([vepo, "init"], repo)

        t0 = time.perf_counter()
        friction = []
        cache_root = Path.home() / ".cache/vepo/skeletons"
        # Establish a clean baseline before measuring QA run disk delta
        run([vepo, "gc", "--all"], Path.cwd())
        disk_before_mb = dir_size_mb(cache_root)

        # Measure cold skeleton build time on w0 before starting 4 leased workers
        run([vepo, "new", "w0"], repo)
        rc_cold, _, err_cold, cold_wall_ms = run([vepo, "run", "--no-capture", "w0", "--", "/usr/bin/true"], repo)
        cold_reported = parse_vepo_metric(err_cold, "cold")
        metrics["c_5k_cold_ms"] = cold_reported if cold_reported is not None else cold_wall_ms
        if rc_cold != 0:
            friction.append(f"5k cold run failed: {err_cold.strip()}")

        # Start 4 leased workers
        run([vepo, "lease", "start", "w0"], repo)
        for i in range(1, 4):
            run([vepo, "new", f"w{i}"], repo)
            run([vepo, "lease", "start", f"w{i}"], repo)

        try:
            # Single leased cat (median of 3)
            cat_times = []
            for _ in range(3):
                rc, _, _, dt = run([vepo, "run", "--no-capture", "w0", "--", "cat", "pkg_00/mod_000.ts"], repo)
                assert rc == 0
                cat_times.append(dt)
            metrics["c_5k_lease_cat_ms"] = statistics.median(cat_times)

            # MCP `vepo_run` reusing active lease `w0` (zero CLI spawn + zero tree scan!)
            mcp_p = subprocess.Popen([vepo, "mcp"], cwd=str(repo), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            try:
                assert mcp_p.stdin and mcp_p.stdout
                mcp_times = []
                for rid in range(1, 4):
                    req = json.dumps({"jsonrpc": "2.0", "id": rid, "method": "tools/call", "params": {"name": "vepo_run", "arguments": {"delta": "w0", "command": ["cat", "pkg_00/mod_000.ts"], "capture": False}}})
                    mt0 = time.perf_counter()
                    mcp_p.stdin.write(req + "\n")
                    mcp_p.stdin.flush()
                    resp = json.loads(mcp_p.stdout.readline())
                    mcp_times.append((time.perf_counter() - mt0) * 1000.0)
                    txt = resp.get("result", {}).get("content", [{}])[0].get("text", "{}")
                    parsed = json.loads(txt)
                    if not parsed.get("leased"):
                        friction.append(f"MCP vepo_run did not reuse active lease: {parsed}")
                metrics["c_5k_mcp_lease_run_ms"] = statistics.median(mcp_times)
            finally:
                if mcp_p.stdin:
                    mcp_p.stdin.close()
                mcp_p.wait(timeout=5)

            # 4-agent parallel leased wave
            wt0 = time.perf_counter()
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
                futs = [ex.submit(run, [vepo, "run", "--no-capture", f"w{i}", "--", "cat", f"pkg_0{i}/mod_000.ts"], repo) for i in range(4)]
                rcs = [f.result()[0] for f in futs]
            metrics["c_5k_wave4_ms"] = (time.perf_counter() - wt0) * 1000.0
            if any(r != 0 for r in rcs):
                friction.append(f"5k wave4 had non-zero exit: {rcs}")
        finally:
            for i in range(4):
                run([vepo, "lease", "end", f"w{i}"], repo)

        # Indexed broad & scoped grep (warm index on 1st call, median of 3 warm runs)
        run([vepo, "grep", "w0", "DEFINITELY_NOT_PRESENT_999"], repo)
        gb_samples, gs_samples = [], []
        for _ in range(3):
            rc_gb, _, _, dt_b = run([vepo, "grep", "w0", "DEFINITELY_NOT_PRESENT_999"], repo)
            rc_gs, _, _, dt_s = run([vepo, "grep", "w0", "DEFINITELY_NOT_PRESENT_999", "pkg_00/mod_000.ts"], repo)
            if rc_gb != 1 or rc_gs != 1:
                friction.append(f"POSIX grep miss expected exit 1, got broad={rc_gb} scoped={rc_gs}")
            gb_samples.append(dt_b)
            gs_samples.append(dt_s)
        gb_ms = statistics.median(gb_samples)
        gs_ms = statistics.median(gs_samples)
        metrics["c_5k_grep_broad_miss_ms"] = gb_ms
        metrics["c_5k_grep_scoped_miss_ms"] = gs_ms

        # 64 MiB ignored .pyc capture RSS guard (must classify before reading bytes -> low peak RSS)
        if sys.platform == "darwin" and Path("/usr/bin/time").is_file():
            rc_rss, _, err_rss, _ = run(
                ["/usr/bin/time", "-l", vepo, "run", "w0", "--", "sh", "-c", "dd if=/dev/zero of=huge.pyc bs=1048576 count=64 2>/dev/null"],
                repo,
            )
            if rc_rss == 0:
                for ln in err_rss.splitlines():
                    if "maximum resident set size" in ln:
                        try:
                            rss_bytes = int(ln.strip().split()[0])
                            metrics["c_pyc_peak_rss_mb"] = round(rss_bytes / (1024.0 * 1024.0), 1)
                        except ValueError:
                            pass

        # Batched export of 32 edited files
        batch_32 = [{"path": f"pkg_00/mod_{i:03d}.ts", "content": f"export const edited_{i} = true;\n"} for i in range(32)]
        run([vepo, "edit", "w0", "--batch", "-"], repo, stdin_data=json.dumps(batch_32))
        rc_exp, _, err_exp, exp_ms = run([vepo, "export", "w0", "--branch", "exp-32", "-m", "32 files"], repo)
        metrics["c_5k_export_32_ms"] = exp_ms
        if rc_exp != 0:
            friction.append(f"export 32 failed: {err_exp.strip()}")

        ok_c3 = len(friction) == 0
        results.append(
            CheckResult(
                "C",
                "scale_5000_files_lease_grep_export",
                ok_c3,
                (time.perf_counter() - t0) * 1000,
                f"lease={metrics['c_5k_lease_cat_ms']:.1f}ms wave4={metrics['c_5k_wave4_ms']:.1f}ms grep={gb_ms:.1f}ms exp32={exp_ms:.1f}ms",
                friction,
            )
        )

    # Sweep temp repo skeleton via `vepo gc --all` and verify disk hygiene
    run([vepo, "gc", "--all"], Path.cwd())
    disk_after_mb = dir_size_mb(Path.home() / ".cache/vepo/skeletons")
    metrics["c_cache_delta_mb"] = round(disk_after_mb - disk_before_mb, 2)
    return results


# ---------------------------------------------------------------------------
# Pipeline D: Chaos SIGKILL, 4-way flock Contention, Bidirectional Mount,
#             vepo try / apply, Worktrunk shim
# ---------------------------------------------------------------------------
def run_pipeline_d(vepo: str, repo_root: Path, metrics: dict[str, float]) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-qa-d-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "src").mkdir()
        (repo / "src/app.ts").write_text("export const v = 1;\n")
        (repo / "vepo.toml").write_text('preview_cmd = "echo TRY_OK:$VEPO_DELTA"\n')
        git_commit_all(repo, "initial")
        run([vepo, "init"], repo)
        run([vepo, "new", "d1"], repo)

        # D1: SIGKILL mid-run recovery + 4-way parallel flock contention
        t0 = time.perf_counter()
        friction: list[str] = []
        victim = subprocess.Popen(
            [vepo, "run", "d1", "--", "sh", "-c", "echo JUNK > src/crash.txt && sleep 20"],
            cwd=str(repo),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(0.4)
        victim.send_signal(signal.SIGKILL)
        victim.wait(timeout=5)
        rc_chk, _, _, _ = run([vepo, "run", "--no-capture", "d1", "--", "test", "!", "-e", "src/crash.txt"], repo)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [ex.submit(run, [vepo, "run", "--no-capture", "d1", "--", "sh", "-c", "sleep 0.1 && printf '%s' \"$VEPO_SLOT\""], repo) for _ in range(4)]
            outs = [f.result() for f in futs]
        slots = {o[1].strip() for o in outs if o[0] == 0}
        ok_d1 = rc_chk == 0 and all(o[0] == 0 for o in outs) and len(slots) >= 2
        if not ok_d1:
            friction.append(f"D1 chaos/flock failed: crash_clean={rc_chk} slots={slots}")
        results.append(CheckResult("D", "sigkill_recovery_and_4way_flock_contention", ok_d1, (time.perf_counter() - t0) * 1000, f"distinct_slots={len(slots)}", friction))

        # D2: Bidirectional vepo mount + vepo try + vepo apply + vepo-wt shim
        t0 = time.perf_counter()
        friction = []
        mnt = subprocess.Popen(
            [vepo, "mount", "d1", "--poll-ms", "40"],
            cwd=str(repo),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            mlink = repo / ".vepo/mounts/d1/src/app.ts"
            dl = time.time() + 5.0
            while not mlink.is_file() and time.time() < dl:
                time.sleep(0.05)
            mounted_ok = mlink.is_file()
            if mounted_ok:
                mlink.write_text("export const v = 42;\n")
                dl2 = time.time() + 4.0
                lifted_ok = False
                while time.time() < dl2:
                    _, out_r, _, _ = run([vepo, "read", "d1", "src/app.ts"], repo)
                    if "42" in out_r:
                        lifted_ok = True
                        break
                    time.sleep(0.05)
            else:
                lifted_ok = False
        finally:
            run([vepo, "unmount", "d1"], repo)
            try:
                mnt.wait(timeout=3)
            except subprocess.TimeoutExpired:
                mnt.kill()

        rc_try, out_try, err_try, _ = run([vepo, "try", "d1"], repo)
        rc_pty, out_pty, err_pty, _ = run([vepo, "run", "--no-capture", "--pty", "d1", "--", "sh", "-c", "test -t 1 && echo PTY_OK"], repo)
        wt_shim = repo_root / "scripts/vepo-wt"
        rc_wt1, _, err_wt1, _ = run([str(wt_shim), "switch", "-c", "wt-demo"], repo, env={"VEPO_BIN": vepo})
        rc_wt2, out_wt2, _, _ = run([str(wt_shim), "list"], repo, env={"VEPO_BIN": vepo})
        rc_wt3, _, _, _ = run([str(wt_shim), "remove", "wt-demo"], repo, env={"VEPO_BIN": vepo})
        ok_d2 = mounted_ok and lifted_ok and rc_try == 0 and "TRY_OK:d1" in out_try and rc_pty == 0 and "PTY_OK" in out_pty and rc_wt1 == 0 and "wt-demo" in out_wt2 and rc_wt3 == 0
        if not ok_d2:
            friction.append(f"D2 handoff failed: mount={mounted_ok} lift={lifted_ok} try={rc_try}/{out_try.strip()!r} pty={rc_pty}/{out_pty.strip()!r} wt={rc_wt1}/{rc_wt2}/{rc_wt3} {err_try} {err_pty} {err_wt1}")
        results.append(CheckResult("D", "bidirectional_mount_pty_try_and_wt_shim", ok_d2, (time.perf_counter() - t0) * 1000, "mount+pty+try+wt ok", friction))

    return results


def render_scorecard(
    sha: str,
    ts: str,
    results: list[CheckResult],
    metrics: dict[str, float],
    prev_metrics: dict[str, float],
    budget_breaches: list[str],
) -> str:
    passed = sum(1 for r in results if r.passed)
    total = len(results)
    lines = [
        f"# Vepo Closed-Loop QA Scorecard (`{sha}`)",
        "",
        f"- **Timestamp (UTC):** {ts}",
        f"- **Checks Passed:** **{passed}/{total}**",
        f"- **Budget Breaches:** **{len(budget_breaches)}**",
        "",
        "## Pipeline Results",
        "",
        "| Pipeline | Check | Status | Duration | Notes |",
        "|---|---|---|---:|---|",
    ]
    for r in results:
        st = "PASS" if r.passed else "FAIL"
        lines.append(f"| {r.pipeline} | `{r.name}` | {st} | {r.duration_ms:.0f} ms | {r.detail} |")

    lines += [
        "",
        "## Performance & Hygiene Metrics",
        "",
        "| Metric | Measured | Budget | Prev | Delta |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in sorted(metrics.keys()):
        val = metrics[k]
        unit = "MB" if k.endswith("_mb") else "ms"
        bud = f"{BUDGETS_MS[k]:.0f} {unit}" if k in BUDGETS_MS else "—"
        if k in prev_metrics:
            pv = prev_metrics[k]
            diff = val - pv
            delta_s = f"{diff:+.1f} {unit}"
            prev_s = f"{pv:.1f} {unit}"
        else:
            prev_s = "—"
            delta_s = "—"
        lines.append(f"| `{k}` | {val:.1f} {unit} | {bud} | {prev_s} | {delta_s} |")

    all_friction = list(budget_breaches)
    for r in results:
        for f in r.friction:
            all_friction.append(f"[{r.pipeline}/{r.name}] {f}")

    lines += ["", "## Automated Friction & Regression Flags", ""]
    if not all_friction:
        lines.append("- None! All checks passed within performance and hygiene budgets.")
    else:
        for f in all_friction:
            lines.append(f"- {f}")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run Vepo Closed-Loop QA Pipelines (A-D)")
    ap.add_argument("--vepo", default="./target/release/vepo", help="Path to vepo binary")
    ap.add_argument("--pipelines", default="A,B,C,D", help="Comma-separated pipelines to run (A,B,C,D)")
    ap.add_argument("--out-dir", default="qa_reports", help="Directory for Markdown/JSON scorecards")
    args = ap.parse_args()

    repo_root = Path.cwd().resolve()
    vepo = str(Path(args.vepo).resolve())
    if not Path(vepo).is_file():
        print(f"ERROR: vepo binary not found at {vepo}", file=sys.stderr)
        return 2

    selected = {p.strip().upper() for p in args.pipelines.split(",") if p.strip()}
    _, sha_out, _, _ = run(["git", "rev-parse", "--short", "HEAD"], repo_root)
    sha = sha_out.strip() or "unknown"
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")

    out_dir = repo_root / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    prev_metrics: dict[str, float] = {}
    latest_json = out_dir / "latest.json"
    if latest_json.is_file():
        try:
            prev_metrics = json.loads(latest_json.read_text()).get("metrics", {})
        except Exception:
            pass

    metrics: dict[str, float] = {}
    results: list[CheckResult] = []
    if "A" in selected:
        results.extend(run_pipeline_a(vepo, metrics))
    if "B" in selected:
        results.extend(run_pipeline_b(vepo, metrics))
    if "C" in selected:
        results.extend(run_pipeline_c(vepo, metrics))
    if "D" in selected:
        results.extend(run_pipeline_d(vepo, repo_root, metrics))

    budget_breaches: list[str] = []
    for k, limit in BUDGETS_MS.items():
        if k in metrics and metrics[k] > limit:
            u = "MB" if k.endswith("_mb") else "ms"
            budget_breaches.append(f"BUDGET BREACH: `{k}` = {metrics[k]:.1f}{u} > {limit:.0f}{u}")

    md = render_scorecard(sha, ts, results, metrics, prev_metrics, budget_breaches)
    payload = {
        "sha": sha,
        "timestamp": ts,
        "results": [asdict(r) for r in results],
        "metrics": metrics,
        "budget_breaches": budget_breaches,
        "load": bench_guard.record(),
    }
    (out_dir / f"{ts}-{sha}.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out_dir / f"{ts}-{sha}.md").write_text(md)
    latest_json.write_text(json.dumps(payload, indent=2) + "\n")
    (out_dir / "latest.md").write_text(md)

    print(md)
    any_fail = any(not r.passed for r in results)
    return 1 if any_fail else 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("qa_pipeline", main))
