#!/usr/bin/env python3
"""
vepo Real-World Dogfooding & Benchmark Suite (Local / On-Demand, Not for CI).

Exercises every major vepo workflow end-to-end, benchmarks vepo against
alternatives (`git worktree`, CoW `cp -c`, full `cp -R`), optionally dogfoods
against a real repository on disk (via an isolated temp clone), and writes a
repeatable JSON + Markdown scorecard with baseline regression diffing.

Scenarios:
  1. slot_harness         - `vepo slot` create/sync/remove hooks, parallel slots, zero host churn
  2. rollforward_scale    - 3k-file repo: cold slot vs warm hit vs incremental roll-forward vs `git worktree`
  3. semantic_merge       - Multi-language AST compose (TS/Py/Rust/JSON/TOML/imports/LCA/rename) vs `git merge`
  4. speculative_queue    - `vepo queue` bisection, `vepo compose` + `vepo land` of the accepted Deltas + `vepo export --append` multi-round PR workflow
  5. direct_mode_mcp      - Zero-checkout read/grep/symbols/batch-edit + `vepo mcp` digest-CAS loop
  6. isolation_security   - `--readonly`, `--net-isolate`, dirty host isolation, linked worktree HEAD guard
  7. live_preview         - `vepo serve` live dev-server preview with hot-synced agent edits
  8. head_to_head         - Head-to-head `compare.py` benchmark + disk footprint & `vepo gc --all`
  9. real_repo (optional) - Non-destructive dogfood benchmark on any local repo via `--real-repo <path>`

Usage:
  python3 scripts/dogfood_suite.py
  python3 scripts/dogfood_suite.py --scenarios slot_harness,rollforward_scale,semantic_merge
  python3 scripts/dogfood_suite.py --real-repo /path/to/some/repo
  python3 scripts/dogfood_suite.py --baseline .notes/dogfood/latest.json
"""

from __future__ import annotations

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
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
from queue_land import queue_then_land  # noqa: E402


REPO_ROOT = Path(__file__).resolve().parent.parent


def default_vepo_bin() -> str:
    if env_bin := os.environ.get("VEPO_BIN"):
        return env_bin
    rel = REPO_ROOT / "target" / "release" / "vepo"
    if rel.exists():
        return str(rel)
    if found := shutil.which("vepo"):
        return found
    return str(rel)


@dataclass
class CheckResult:
    scenario: str
    name: str
    passed: bool
    duration_ms: float
    detail: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)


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
    run(["git", "init", "-b", "main", "-q"], repo)
    run(["git", "config", "user.email", "dogfood@vepo.local"], repo)
    run(["git", "config", "user.name", "Vepo Dogfood"], repo)


def git_commit_all(repo: Path, msg: str) -> str:
    run(["git", "add", "-A"], repo)
    rc, _, err, _ = run(["git", "commit", "-q", "-m", msg], repo)
    assert rc == 0, f"git commit failed: {err}"
    _, sha, _, _ = run(["git", "rev-parse", "HEAD"], repo)
    return sha.strip()


def dir_size_kb(path: Path) -> int:
    if not path.exists():
        return 0
    rc, out, _, _ = run(["du", "-sk", str(path)], path.parent if path.parent.exists() else REPO_ROOT)
    if rc != 0 or not out.strip():
        return 0
    return int(out.split()[0])


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def fmt_ms(ms: float) -> str:
    return f"{ms / 1000.0:.2f} s" if ms >= 1000.0 else f"{ms:.1f} ms"


def fmt_kb(kb: int) -> str:
    if kb >= 1024 * 1024:
        return f"{kb / (1024 * 1024):.2f} GiB"
    if kb >= 1024:
        return f"{kb / 1024:.1f} MiB"
    return f"{kb} KiB"


# ---------------------------------------------------------------------------
# Scenario 1: Agent Slot Lifecycle & Hooks
# ---------------------------------------------------------------------------
def scenario_slot_harness(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-slot-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "src").mkdir()
        (repo / "src/app.ts").write_text("export function base() {\n  return 0;\n}\n")
        git_commit_all(repo, "init")

        # Auto-init + cold slot create
        rc_a, out_a, err_a, ms_a = run([vepo, "slot", "create", "agent-a"], repo)
        slot_a = Path(out_a.strip())
        ok_a = rc_a == 0 and slot_a.is_dir() and len(out_a.strip().splitlines()) == 1
        results.append(CheckResult("slot_harness", "slot_create_auto_init", ok_a, ms_a,
                                   f"path={slot_a.name}" if ok_a else err_a,
                                   {"slot_create_cold_ms": round(ms_a, 1)}))

        # Parallel slot create
        rc_b, out_b, err_b, ms_b = run([vepo, "slot", "create", "agent-b"], repo)
        slot_b = Path(out_b.strip())
        ok_b = rc_b == 0 and slot_b.is_dir() and slot_b != slot_a
        results.append(CheckResult("slot_harness", "slot_create_parallel", ok_b, ms_b,
                                   f"distinct={slot_b != slot_a}" if ok_b else err_b,
                                   {"slot_create_parallel_ms": round(ms_b, 1)}))

        # Edit inside both slots + hook sync (Codex) + hook remove (Claude Code)
        (slot_a / "src/app.ts").write_text(
            "export function base() {\n  return 0;\n}\n\nexport function featA() {\n  return 1;\n}\n"
        )
        (slot_b / "src/app.ts").write_text(
            "export function base() {\n  return 0;\n}\n\nexport function featB() {\n  return 2;\n}\n"
        )
        hook_a = json.dumps({"cwd": str(slot_a / "src"), "hook_event_name": "PostToolUse"})
        rc_sa, _, err_sa, ms_sa = run([vepo, "slot", "sync", "--from-hook"], slot_a / "src", stdin_data=hook_a)
        hook_rm_b = json.dumps({"worktree_path": str(slot_b)})
        rc_rb, _, err_rb, ms_rb = run([vepo, "slot", "remove", "--from-hook"], slot_b, stdin_data=hook_rm_b)
        rc_ra, _, err_ra, _ = run([vepo, "slot", "remove", "agent-a"], repo)

        rc_c, out_c, err_c, ms_c = run([vepo, "compose", "agent-a", "agent-b", "--as", "both"], repo)
        _, content, _, _ = run([vepo, "read", "both", "src/app.ts"], repo)
        _, host_status, _, _ = run(["git", "status", "--porcelain"], repo)
        ok_flow = (
            rc_sa == 0 and rc_rb == 0 and rc_ra == 0 and rc_c == 0
            and "0 conflicts" in out_c
            and "featA" in content and "featB" in content
            and host_status.strip() == ""
        )
        results.append(CheckResult("slot_harness", "hook_sync_remove_and_compose", ok_flow,
                                   ms_sa + ms_rb + ms_c,
                                   f"sync={ms_sa:.1f}ms rm={ms_rb:.1f}ms compose={ms_c:.1f}ms clean_host={host_status.strip()==''}",
                                   {"slot_sync_ms": round(ms_sa, 1), "slot_remove_ms": round(ms_rb, 1)}))
    return results


# ---------------------------------------------------------------------------
# Scenario 2: Scale & Incremental Warm-Skeleton Roll-Forward
# ---------------------------------------------------------------------------
def scenario_rollforward_scale(vepo: str, scale_files: int) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-scale-") as td:
        root = Path(td)
        repo = root / "repo"
        repo.mkdir()
        git_init(repo)

        # Generate `scale_files` tracked files across nested packages
        pkgs = 10
        per_pkg = max(1, scale_files // pkgs)
        for p_idx in range(pkgs):
            d = repo / "packages" / f"pkg-{p_idx}" / "src"
            d.mkdir(parents=True)
            for f_idx in range(per_pkg):
                (d / f"mod_{f_idx:04d}.ts").write_text(
                    f"export const ID_{p_idx}_{f_idx} = {f_idx};\n"
                )
        (repo / "run.sh").write_text("#!/bin/sh\necho v1\n")
        c1 = git_commit_all(repo, f"C1: {scale_files} tracked files")
        run([vepo, "init"], repo)
        run([vepo, "new", "d1"], repo)

        # 1. Cold mount at C1
        rc1, _, err1, cold_ms = run(
            [vepo, "run", "--no-capture", "d1", "--", "cat", "packages/pkg-0/src/mod_0000.ts"], repo
        )
        results.append(CheckResult("rollforward_scale", f"cold_slot_{scale_files}_files", rc1 == 0, cold_ms,
                                   f"cold={fmt_ms(cold_ms)}" if rc1 == 0 else err1,
                                   {"cold_slot_ms": round(cold_ms, 1)}))

        # 2. Warm hit at C1 (median of 3)
        warm_times = []
        ok_warm = True
        for _ in range(3):
            rcw, _, _, ms_w = run(
                [vepo, "run", "--no-capture", "d1", "--", "cat", "packages/pkg-0/src/mod_0000.ts"], repo
            )
            ok_warm = ok_warm and rcw == 0
            warm_times.append(ms_w)
        warm_med = statistics.median(warm_times)
        results.append(CheckResult("rollforward_scale", "warm_slot_hit", ok_warm, warm_med,
                                   f"median={fmt_ms(warm_med)}",
                                   {"warm_slot_ms": round(warm_med, 1)}))

        # 3. Advance HEAD to C2 (edit 3 files, delete 1, chmod +x, add symlink)
        for i in range(3):
            (repo / "packages/pkg-0/src" / f"mod_000{i}.ts").write_text(f"export const V2_{i} = true;\n")
        (repo / "packages/pkg-1/src/mod_0000.ts").unlink()
        os.chmod(repo / "run.sh", 0o755)
        os.symlink("packages/pkg-0/src/mod_0000.ts", repo / "entry-link.ts")
        c2 = git_commit_all(repo, "C2: small incremental commit")
        run([vepo, "new", "d2"], repo)

        # Incremental roll-forward on vepo vs `git worktree add`
        check_cmd = (
            "grep -q V2_0 packages/pkg-0/src/mod_0000.ts && "
            "test ! -e packages/pkg-1/src/mod_0000.ts && "
            "test -x run.sh && test -L entry-link.ts && "
            "test -z \"$(git status --porcelain)\""
        )
        rc2, _, err2, rf_ms = run(
            [vepo, "run", "--no-capture", "d2", "--", "sh", "-c", check_cmd], repo
        )
        wt_dir = root / "wt-c2"
        rc_wt, _, _, wt_ms = run(["git", "worktree", "add", "-q", "--detach", str(wt_dir), c2], repo)
        run(["git", "worktree", "remove", "--force", str(wt_dir)], repo)

        speedup = (wt_ms / rf_ms) if rf_ms > 0 else 0.0
        results.append(CheckResult(
            "rollforward_scale", "incremental_roll_forward_vs_worktree",
            rc2 == 0 and rc_wt == 0, rf_ms,
            f"vepo_rollforward={fmt_ms(rf_ms)} vs git_worktree={fmt_ms(wt_ms)} ({speedup:.1f}x)" if rc2 == 0 else err2,
            {"rollforward_ms": round(rf_ms, 1), "git_worktree_ms": round(wt_ms, 1), "rollforward_speedup": round(speedup, 2)},
        ))

        # 4. Leased execution latency (5 consecutive commands in active lease)
        rc_ls, _, err_ls, _ = run([vepo, "lease", "start", "d2"], repo)
        lease_times = []
        ok_lease = rc_ls == 0
        for _ in range(5):
            rcl, _, _, msl = run(
                [vepo, "run", "--no-capture", "d2", "--", "cat", "packages/pkg-0/src/mod_0000.ts"], repo
            )
            ok_lease = ok_lease and rcl == 0
            lease_times.append(msl)
        run([vepo, "lease", "stop", "d2"], repo)
        lease_med = statistics.median(lease_times) if lease_times else 0.0
        results.append(CheckResult("rollforward_scale", "leased_exec_median", ok_lease, lease_med,
                                   f"median={fmt_ms(lease_med)} (5 runs)" if ok_lease else err_ls,
                                   {"leased_exec_median_ms": round(lease_med, 1)}))

        # 5. Multi-base `--base C1` vs `--base C2` isolation
        run([vepo, "new", "pinned-c1", "--base", c1], repo)
        rc_mb, out_mb, err_mb, ms_mb = run(
            [vepo, "run", "--no-capture", "pinned-c1", "--", "sh", "-c",
             f"test \"$(git rev-parse HEAD)\" = '{c1}' && test -e packages/pkg-1/src/mod_0000.ts"],
            repo,
        )
        results.append(CheckResult("rollforward_scale", "multi_base_isolation", rc_mb == 0, ms_mb,
                                   f"base={c1[:8]} ok" if rc_mb == 0 else f"{out_mb} {err_mb}"))
    return results


# ---------------------------------------------------------------------------
# Scenario 3: Multi-Language Semantic Merge Matrix vs Plain Git
# ---------------------------------------------------------------------------
def scenario_semantic_merge(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-merge-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "src").mkdir()
        (repo / "src/svc.ts").write_text(
            "import { a } from './util';\n\n"
            "/** Old doc */\n"
            "export function calc(x: number) {\n  return a(x);\n}\n"
        )
        (repo / "math.py").write_text("def add(a, b):\n    return a + b\n")
        (repo / "lib.rs").write_text("pub fn alpha() -> i32 {\n    1\n}\n")
        (repo / "package.json").write_text(
            '{\n  "name": "demo",\n  "scripts": {\n    "build": "tsc",\n    "lint": "eslint ."\n  }\n}\n'
        )
        (repo / "Cargo.toml").write_text('[package]\nname = "demo"\n\n[dependencies]\nserde = "1"\n')
        (repo / "flag.txt").write_text("flag=off\n")
        git_commit_all(repo, "init")
        run([vepo, "init"], repo)

        # Agent A & Agent B make concurrent edits to ALL 5 files
        run([vepo, "new", "agent-a"], repo)
        run([vepo, "new", "agent-b"], repo)

        # TS: per-specifier import + JSDoc vs per-specifier import + body
        run([vepo, "edit", "agent-a", "src/svc.ts", "--stdin"], repo, stdin_data=(
            "import { a, b } from './util';\n\n"
            "/** Updated doc by A */\n"
            "export function calc(x: number) {\n  return a(x);\n}\n"
        ))
        run([vepo, "edit", "agent-b", "src/svc.ts", "--stdin"], repo, stdin_data=(
            "import { a, type Opts } from './util';\n\n"
            "/** Old doc */\n"
            "export function calc(x: number) {\n  return a(x) + 1;\n}\n"
        ))
        # Python: both append functions at EOF
        run([vepo, "edit", "agent-a", "math.py", "--stdin"], repo, stdin_data=(
            "def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n"
        ))
        run([vepo, "edit", "agent-b", "math.py", "--stdin"], repo, stdin_data=(
            "def add(a, b):\n    return a + b\n\ndef div(a, b):\n    return a / b\n"
        ))
        # Rust: both append functions at EOF
        run([vepo, "edit", "agent-a", "lib.rs", "--stdin"], repo, stdin_data=(
            "pub fn alpha() -> i32 {\n    1\n}\n\npub fn beta() -> i32 {\n    2\n}\n"
        ))
        run([vepo, "edit", "agent-b", "lib.rs", "--stdin"], repo, stdin_data=(
            "pub fn alpha() -> i32 {\n    1\n}\n\npub fn gamma() -> i32 {\n    3\n}\n"
        ))
        # JSON: both add scripts
        run([vepo, "edit", "agent-a", "package.json", "--stdin"], repo, stdin_data=(
            '{\n  "name": "demo",\n  "scripts": {\n    "build": "tsc",\n    "lint": "eslint .",\n    "test": "vitest"\n  }\n}\n'
        ))
        run([vepo, "edit", "agent-b", "package.json", "--stdin"], repo, stdin_data=(
            '{\n  "name": "demo",\n  "scripts": {\n    "build": "tsc",\n    "lint": "eslint .",\n    "typecheck": "tsc --noEmit"\n  }\n}\n'
        ))
        # TOML: both add dependencies
        run([vepo, "edit", "agent-a", "Cargo.toml", "--stdin"], repo, stdin_data=(
            '[package]\nname = "demo"\n\n[dependencies]\nserde = "1"\nanyhow = "1"\n'
        ))
        run([vepo, "edit", "agent-b", "Cargo.toml", "--stdin"], repo, stdin_data=(
            '[package]\nname = "demo"\n\n[dependencies]\nserde = "1"\nclap = "4"\n'
        ))

        rc_comp, out_comp, err_comp, ms_comp = run(
            [vepo, "compose", "agent-a", "agent-b", "--as", "merged"], repo
        )
        _, ts_out, _, _ = run([vepo, "read", "merged", "src/svc.ts"], repo)
        _, py_out, _, _ = run([vepo, "read", "merged", "math.py"], repo)
        _, rs_out, _, _ = run([vepo, "read", "merged", "lib.rs"], repo)
        _, js_out, _, _ = run([vepo, "read", "merged", "package.json"], repo)
        _, tm_out, _, _ = run([vepo, "read", "merged", "Cargo.toml"], repo)

        ok_ast = (
            rc_comp == 0 and "0 conflicts" in out_comp
            and "b" in ts_out and "type Opts" in ts_out and "Updated doc by A" in ts_out and "+ 1" in ts_out
            and "def mul" in py_out and "def div" in py_out
            and "fn beta" in rs_out and "fn gamma" in rs_out
            and '"test"' in js_out and '"typecheck"' in js_out
            and "anyhow" in tm_out and "clap" in tm_out
        )
        results.append(CheckResult("semantic_merge", "5_lang_ast_compose_zero_conflicts", ok_ast, ms_comp,
                                   f"TS+Py+Rust+JSON+TOML 0 conflicts in {fmt_ms(ms_comp)}" if ok_ast else f"{out_comp} {err_comp}",
                                   {"ast_compose_5_langs_ms": round(ms_comp, 1)}))

        # LCA sibling revert symmetry: parent turns flag=on, alice reverts to off, bob adds file
        run([vepo, "new", "parent"], repo)
        run([vepo, "edit", "parent", "flag.txt", "--stdin"], repo, stdin_data="flag=on\n")
        run([vepo, "fork", "parent", "alice"], repo)
        run([vepo, "fork", "parent", "bob"], repo)
        run([vepo, "edit", "alice", "flag.txt", "--stdin"], repo, stdin_data="flag=off\n")
        run([vepo, "edit", "bob", "bob.txt", "--stdin"], repo, stdin_data="hello\n")

        rc_ab, out_ab, _, ms_lca = run([vepo, "compose", "alice", "bob", "--as", "ab"], repo)
        rc_ba, out_ba, _, _ = run([vepo, "compose", "bob", "alice", "--as", "ba"], repo)
        _, f_ab, _, _ = run([vepo, "read", "ab", "flag.txt"], repo)
        _, f_ba, _, _ = run([vepo, "read", "ba", "flag.txt"], repo)
        ok_lca = (
            rc_ab == 0 and rc_ba == 0 and "0 conflicts" in out_ab and "0 conflicts" in out_ba
            and f_ab.strip() == "flag=off" and f_ba.strip() == "flag=off"
        )
        results.append(CheckResult("semantic_merge", "lca_sibling_revert_symmetry", ok_lca, ms_lca,
                                   "compose(alice,bob)==compose(bob,alice)==flag=off"))
    return results


# ---------------------------------------------------------------------------
# Scenario 4: Speculative Merge Queue + Bisection + Export --append
# ---------------------------------------------------------------------------
def scenario_speculative_queue(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-queue-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "calc.py").write_text("def add(a, b):\n    return a + b\n")
        (repo / "test_calc.py").write_text(
            "import calc\nassert calc.add(2, 3) == 5\n"
            "if hasattr(calc, 'mul'): assert calc.mul(2, 3) == 6\n"
            "if hasattr(calc, 'bad'): assert calc.bad() == 42\n"
        )
        git_commit_all(repo, "init")
        run([vepo, "init"], repo)

        run([vepo, "new", "good-a"], repo)
        run([vepo, "edit", "good-a", "calc.py", "--stdin"], repo, stdin_data=(
            "def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n"
        ))
        run([vepo, "new", "bad-b"], repo)
        run([vepo, "edit", "bad-b", "calc.py", "--stdin"], repo, stdin_data=(
            "def add(a, b):\n    return a + b\n\ndef bad():\n    return 999\n"
        ))
        run([vepo, "new", "good-c"], repo)
        run([vepo, "edit", "good-c", "notes.txt", "--stdin"], repo, stdin_data="ok\n")

        # `vepo queue --land` is unavailable (exit 6): queue-check, then compose and land the accepted set.
        ql = queue_then_land(vepo, ["good-a", "bad-b", "good-c"], ["python3", "test_calc.py"], repo)
        out_q, err_q, ms_q = ql.stdout, f"[{ql.stage} rc={ql.rc}] {ql.stderr}", ql.total_ms
        ok_q = (
            ql.rc == 0
            and ql.accepted == ["good-a", "good-c"]
            and ql.report.get("solo_failed") == ["bad-b"]
            and bool(ql.landed_oid)
            and (repo / "notes.txt").exists()
            and "def mul" in (repo / "calc.py").read_text()
            and "def bad" not in (repo / "calc.py").read_text()
        )
        results.append(CheckResult("speculative_queue", "queue_bisect_and_land", ok_q, ms_q,
                                   f"accepted good-a+good-c, rejected bad-b in {fmt_ms(ms_q)}" if ok_q else f"{out_q} {err_q}",
                                   {"queue_bisect_ms": round(ms_q, 1), "queue_check_ms": round(ql.queue_ms, 1),
                                    "publication_verified": ql.publication_verified}))

        # Multi-round `vepo export --append` (3 fast-forward review commits, zero host churn)
        run([vepo, "new", "pr-feat"], repo)
        ok_exp = True
        exp_ms_total = 0.0
        for r in range(1, 4):
            run([vepo, "edit", "pr-feat", "pr.txt", "--stdin"], repo, stdin_data=f"round {r}\n")
            args = [vepo, "export", "pr-feat", "--branch", "feat/pr-test"]
            if r > 1:
                args.append("--append")
            rc_e, _, err_e, ms_e = run(args, repo)
            exp_ms_total += ms_e
            ok_exp = ok_exp and rc_e == 0
        _, rev_cnt, _, _ = run(["git", "rev-list", "--count", "main..feat/pr-test"], repo)
        ok_exp = ok_exp and rev_cnt.strip() == "3"
        results.append(CheckResult("speculative_queue", "export_append_3_rounds", ok_exp, exp_ms_total,
                                   f"3 fast-forward commits in {fmt_ms(exp_ms_total)}"))
    return results


# ---------------------------------------------------------------------------
# Scenario 5: Zero-Checkout Direct Mode + Digest-CAS MCP
# ---------------------------------------------------------------------------
def scenario_direct_mode_mcp(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-mcp-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "app.ts").write_text("export function greet(name: string) {\n  return `hi ${name}`;\n}\n")
        git_commit_all(repo, "init")
        run([vepo, "init"], repo)
        run([vepo, "new", "d"], repo)

        # POSIX grep exit 1 on 0 matches + symbols + op log/undo
        rc_miss, _, _, ms_g = run([vepo, "grep", "d", "NO_SUCH_TOKEN_XYZ"], repo)
        rc_hit, out_hit, _, _ = run([vepo, "grep", "d", "greet"], repo)
        rc_sym, out_sym, _, _ = run([vepo, "symbols", "d", "app.ts"], repo)
        ok_dir = rc_miss == 1 and rc_hit == 0 and "greet" in out_hit and rc_sym == 0 and "greet" in out_sym
        results.append(CheckResult("direct_mode_mcp", "direct_grep_posix_and_symbols", ok_dir, ms_g,
                                   f"grep_miss_rc={rc_miss} symbols_ok={rc_sym==0}"))

        # MCP JSON-RPC stdio: read -> digest -> concurrent edit -> stale edit rejected!
        init_req = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        read_req = json.dumps({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "vepo_read", "arguments": {"delta": "d", "path": "app.ts"}}
        })
        rc_m1, out_m1, err_m1, ms_m1 = run([vepo, "mcp"], repo, stdin_data=f"{init_req}\n{read_req}\n")
        digest = None
        for line in out_m1.splitlines():
            try:
                obj = json.loads(line)
                if obj.get("id") == 2:
                    txt = obj["result"]["content"][0]["text"]
                    digest = json.loads(txt).get("digest")
            except Exception:
                pass

        # Concurrent edit mutates app.ts
        run([vepo, "edit", "d", "app.ts", "--replace", "hi", "--with", "hello"], repo)

        # Stale edit with old digest MUST fail CAS
        stale_req = json.dumps({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {
                "name": "vepo_edit",
                "arguments": {
                    "delta": "d", "path": "app.ts",
                    "content": "stale overwrite\n", "expected_digest": digest or "bad"
                }
            }
        })
        rc_m2, out_m2, _, ms_m2 = run([vepo, "mcp"], repo, stdin_data=f"{init_req}\n{stale_req}\n")
        stale_rejected = "digest" in out_m2.lower() or "isError" in out_m2
        ok_mcp = rc_m1 == 0 and digest is not None and rc_m2 == 0 and stale_rejected
        results.append(CheckResult("direct_mode_mcp", "mcp_digest_cas_guards_stale_edit", ok_mcp, ms_m1 + ms_m2,
                                   f"digest={(digest or '')[:12]} stale_rejected={stale_rejected}" if ok_mcp else err_m1))
    return results


# ---------------------------------------------------------------------------
# Scenario 6: Isolation & Security Guards
# ---------------------------------------------------------------------------
def scenario_isolation_security(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-iso-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / ".gitignore").write_text("dist/\n")
        (repo / "tests").mkdir()
        (repo / "tests/suite.txt").write_text("original-test\n")
        (repo / "tracked.txt").write_text("COMMITTED\n")
        git_commit_all(repo, "init")
        run([vepo, "init"], repo)
        run([vepo, "new", "iso"], repo)

        # 1. --readonly tests/
        rc_ro, _, _, ms_ro = run(
            [vepo, "run", "iso", "--readonly", "tests", "--", "sh", "-c", "echo tamper >> tests/suite.txt"],
            repo,
        )
        results.append(CheckResult("isolation_security", "readonly_kernel_guard", rc_ro != 0, ms_ro,
                                   f"tamper blocked (exit={rc_ro})"))

        # 2. --net-isolate (loopback works, command succeeds)
        rc_net, out_net, err_net, ms_net = run(
            [vepo, "run", "--no-capture", "--net-isolate", "iso", "--", "echo", "isolated-ok"],
            repo,
        )
        results.append(CheckResult("isolation_security", "net_isolate_exec", rc_net == 0 and "isolated-ok" in out_net,
                                   ms_net, f"rc={rc_net}" if rc_net == 0 else err_net))

        # 3. Dirty host tracked file never leaks into slot
        (repo / "tracked.txt").write_text("DIRTY_HOST\n")
        rc_dh, out_dh, err_dh, ms_dh = run(
            [vepo, "run", "--no-capture", "iso", "--", "cat", "tracked.txt"], repo
        )
        run(["git", "checkout", "--", "tracked.txt"], repo)
        results.append(CheckResult("isolation_security", "dirty_host_isolated",
                                   rc_dh == 0 and out_dh.strip() == "COMMITTED", ms_dh,
                                   f"saw={out_dh.strip()!r}" if rc_dh == 0 else err_dh))

        # 4. `--no-capture` auto-persists cacheable `dist/` across runs with lifted=0
        rc_d1, _, err_d1, ms_d1 = run(
            [vepo, "run", "--no-capture", "iso", "--", "sh", "-c", "mkdir -p sdk/dist && printf built > sdk/dist/out.js"],
            repo,
        )
        rc_d2, out_d2, err_d2, ms_d2 = run(
            [vepo, "run", "--no-capture", "iso", "--", "cat", "sdk/dist/out.js"],
            repo,
        )
        ok_dist = rc_d1 == 0 and "lifted=0" in err_d1 and rc_d2 == 0 and out_d2.strip() == "built"
        results.append(CheckResult("isolation_security", "no_capture_auto_persists_dist", ok_dist, ms_d1 + ms_d2,
                                   f"dist persisted with lifted=0 ({fmt_ms(ms_d2)} reuse)" if ok_dist else f"{err_d1} {err_d2}"))
    return results


# ---------------------------------------------------------------------------
# Scenario 7: Live Preview (`vepo serve` with live-synced edits)
# ---------------------------------------------------------------------------
def scenario_live_preview(vepo: str) -> list[CheckResult]:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="vepo-df-serve-") as td:
        repo = Path(td)
        git_init(repo)
        (repo / "msg.txt").write_text("hello-v1")
        (repo / "server.py").write_text(
            "import http.server, os\n"
            "class H(http.server.BaseHTTPRequestHandler):\n"
            "    def do_GET(self):\n"
            "        self.send_response(200); self.end_headers()\n"
            "        self.wfile.write(open('msg.txt','rb').read())\n"
            "    def log_message(self, *a): pass\n"
            "http.server.HTTPServer(('127.0.0.1', int(os.environ['PORT'])), H).serve_forever()\n"
        )
        git_commit_all(repo, "init")
        run([vepo, "init"], repo)
        run([vepo, "new", "preview"], repo)

        port = free_port()
        t0 = time.perf_counter()
        proc = subprocess.Popen(
            [vepo, "serve", "preview", "--port", str(port), "--", "python3", "server.py"],
            cwd=str(repo),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        v1 = v2 = ""
        try:
            # Wait for v1
            deadline = time.time() + 10.0
            while time.time() < deadline:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1.0) as r:
                        v1 = r.read().decode().strip()
                        break
                except Exception:
                    time.sleep(0.1)

            # Edit via Direct Mode while server is running, wait for live sync to v2
            run([vepo, "edit", "preview", "msg.txt", "--stdin"], repo, stdin_data="hello-v2")
            deadline2 = time.time() + 10.0
            while time.time() < deadline2:
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1.0) as r:
                        body = r.read().decode().strip()
                        if body == "hello-v2":
                            v2 = body
                            break
                except Exception:
                    pass
                time.sleep(0.1)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        dt_ms = (time.perf_counter() - t0) * 1000.0
        ok = v1 == "hello-v1" and v2 == "hello-v2"
        results.append(CheckResult("live_preview", "serve_live_sync_v1_to_v2", ok, dt_ms,
                                   f"v1={v1!r} -> v2={v2!r} in {fmt_ms(dt_ms)}"))
    return results


# ---------------------------------------------------------------------------
# Scenario 8: Head-to-Head vs Alternatives (`compare.py`) + Disk Hygiene
# ---------------------------------------------------------------------------
def scenario_head_to_head(vepo: str, agents: int, dep_files: int) -> tuple[list[CheckResult], dict[str, Any]]:
    results: list[CheckResult] = []
    compare_script = REPO_ROOT / "scripts/compare.py"
    rc, out, err, ms = run(
        [sys.executable, str(compare_script), "--agents", str(agents), "--dep-files", str(dep_files), "--json"],
        REPO_ROOT,
        env={"VEPO_BIN": vepo},
        timeout=240.0,
    )
    comp_data: dict[str, Any] = {}
    ok = False
    detail = err[:200]
    metrics: dict[str, Any] = {}
    if rc == 0:
        try:
            comp_data = json.loads(out)
            rows = {r["name"]: r for r in comp_data.get("results", [])}
            vr = rows.get("vepo", {})
            wr = rows.get("git worktree", {})
            ok = (
                vr.get("merge_conflicts", 99) == 0
                and vr.get("spawn_total_ms", 1e9) < wr.get("spawn_total_ms", 0)
            )
            detail = (
                f"vepo={fmt_ms(vr.get('spawn_total_ms', 0))} (0 conflicts) vs "
                f"worktree={fmt_ms(wr.get('spawn_total_ms', 0))} ({wr.get('merge_conflicts', '?')} conflicts)"
            )
            metrics = {
                "vepo_spawn_ms": round(vr.get("spawn_total_ms", 0.0), 1),
                "worktree_spawn_ms": round(wr.get("spawn_total_ms", 0.0), 1),
                "vepo_conflicts": vr.get("merge_conflicts"),
                "worktree_conflicts": wr.get("merge_conflicts"),
            }
        except Exception as exc:
            detail = f"JSON parse error: {exc}"
    results.append(CheckResult("head_to_head", f"compare_{agents}_agents_{dep_files}_deps", ok, ms, detail, metrics))
    return results, comp_data


# ---------------------------------------------------------------------------
# Scenario 9 (Optional): Non-Destructive Real-Repo Dogfood Benchmark
# ---------------------------------------------------------------------------
def scenario_real_repo(vepo: str, real_repo: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    if not (real_repo / ".git").exists():
        return [CheckResult("real_repo", "validate_repo", False, 0.0, f"not a git repo: {real_repo}")]

    with tempfile.TemporaryDirectory(prefix="vepo-df-real-") as td:
        clone_dir = Path(td) / real_repo.name
        rc_cl, _, err_cl, ms_cl = run(["git", "clone", "-q", "--local", str(real_repo), str(clone_dir)], Path(td))
        if rc_cl != 0:
            return [CheckResult("real_repo", "local_clone", False, ms_cl, err_cl)]

        _, files_out, _, _ = run(["git", "ls-files"], clone_dir)
        tracked_count = len(files_out.splitlines())

        run([vepo, "init"], clone_dir)
        run([vepo, "new", "df-real"], clone_dir)

        # Cold mount
        rc1, _, err1, cold_ms = run([vepo, "run", "--no-capture", "df-real", "--", "true"], clone_dir)
        # Warm mount
        rc2, _, _, warm_ms = run([vepo, "run", "--no-capture", "df-real", "--", "true"], clone_dir)
        # Broad grep miss (split string so this script itself doesn't match when dogfooding vepo!)
        sentinel = "VEPO_NONEXISTENT_" + "SENTINEL_999"
        rc_g, _, _, grep_ms = run([vepo, "grep", "df-real", sentinel], clone_dir)
        # Incremental roll-forward on a 1-file commit
        (clone_dir / ".vepo-dogfood-touch.txt").write_text("touch\n")
        git_commit_all(clone_dir, "dogfood touch")
        run([vepo, "new", "df-real-2"], clone_dir)
        rc3, _, err3, rf_ms = run(
            [vepo, "run", "--no-capture", "df-real-2", "--", "cat", ".vepo-dogfood-touch.txt"], clone_dir
        )

        # Clean up this temp repo's cache via `vepo gc`
        run([vepo, "drop", "df-real"], clone_dir)
        run([vepo, "drop", "df-real-2"], clone_dir)
        run([vepo, "gc"], clone_dir)

        ok = rc1 == 0 and rc2 == 0 and rc_g == 1 and rc3 == 0
        results.append(CheckResult(
            "real_repo", f"dogfood_{real_repo.name}_{tracked_count}_files", ok, cold_ms + warm_ms + rf_ms,
            f"cold={fmt_ms(cold_ms)} warm={fmt_ms(warm_ms)} rollforward={fmt_ms(rf_ms)} grep_miss={fmt_ms(grep_ms)}",
            {
                "tracked_files": tracked_count,
                "real_cold_ms": round(cold_ms, 1),
                "real_warm_ms": round(warm_ms, 1),
                "real_rollforward_ms": round(rf_ms, 1),
                "real_grep_miss_ms": round(grep_ms, 1),
            },
        ))
    return results


def render_markdown(report: dict[str, Any], baseline: dict[str, Any] | None) -> str:
    lines = [
        "# vepo Real-World Dogfooding & Benchmark Report",
        "",
        f"- **Timestamp:** `{report['timestamp']}`",
        f"- **Commit:** `{report['git_sha']}`",
        f"- **Platform:** `{report['platform']}`",
        f"- **Summary:** **{report['passed']}/{report['total']}** checks passed",
        "",
        "## Checks & Latency",
        "",
        "| Scenario | Check | Status | Duration | Details |",
        "|---|---|:-:|---:|---|",
    ]
    for c in report["checks"]:
        st = "✓" if c["passed"] else "✗"
        lines.append(f"| `{c['scenario']}` | `{c['name']}` | {st} | {fmt_ms(c['duration_ms'])} | {c['detail']} |")

    if report.get("metrics"):
        lines += ["", "## Key Metrics", "", "| Metric | Value | Baseline | Delta |", "|---|---:|---:|---:|"]
        base_m = (baseline or {}).get("metrics", {})
        for k, v in sorted(report["metrics"].items()):
            bv = base_m.get(k)
            delta_str = "–"
            if isinstance(v, (int, float)) and isinstance(bv, (int, float)) and bv != 0:
                pct = ((v - bv) / bv) * 100.0
                flag = " ⚠️" if pct > 25.0 and k.endswith("_ms") else ""
                delta_str = f"{pct:+.1f}%{flag}"
            lines.append(f"| `{k}` | `{v}` | `{bv if bv is not None else '–'}` | {delta_str} |")

    if comp := report.get("head_to_head", {}).get("results"):
        lines += [
            "",
            "## Head-to-Head vs Alternatives",
            "",
            "| Approach | Create Workspaces | Warm Deps | Conflicts | Avg Merge | Disk |",
            "|---|---:|:---:|:---:|---:|---|",
        ]
        for r in comp:
            warm = "✅" if str(r.get("warm_deps", "")).lower().startswith("yes") else "—"
            lines.append(
                f"| {r['name']} | {fmt_ms(r['spawn_total_ms'])} | {warm} | "
                f"{r['merge_conflicts']}/{r['merge_total']} | {fmt_ms(r['merge_avg_ms'])} | {r.get('disk_note', fmt_kb(r.get('disk_kb', 0)))} |"
            )
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="vepo real-world dogfooding & benchmark suite")
    ap.add_argument("--vepo", default=default_vepo_bin(), help="Path to vepo binary")
    ap.add_argument(
        "--scenarios",
        default="slot_harness,rollforward_scale,semantic_merge,speculative_queue,direct_mode_mcp,isolation_security,live_preview,head_to_head",
        help="Comma-separated scenario list",
    )
    ap.add_argument("--scale-files", type=int, default=3000, help="Tracked file count for rollforward_scale")
    ap.add_argument("--agents", type=int, default=4, help="Parallel agents for head_to_head")
    ap.add_argument("--dep-files", type=int, default=2000, help="node_modules files for head_to_head")
    ap.add_argument("--real-repo", type=Path, default=None, help="Optional real local git repo to dogfood non-destructively")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".notes/dogfood", help="Directory for JSON + MD reports")
    ap.add_argument("--baseline", type=Path, default=None, help="Optional previous JSON report for regression diffing")
    args = ap.parse_args()

    selected = [s.strip() for s in args.scenarios.split(",") if s.strip()]
    if args.real_repo and "real_repo" not in selected:
        selected.append("real_repo")

    _, sha, _, _ = run(["git", "rev-parse", "--short", "HEAD"], REPO_ROOT)
    print(f"=== vepo Dogfood Suite (bin={args.vepo}, commit={sha.strip()}) ===")

    all_checks: list[CheckResult] = []
    head_to_head_data: dict[str, Any] = {}

    for sc in selected:
        print(f"-> Running [{sc}]...", flush=True)
        if sc == "slot_harness":
            all_checks.extend(scenario_slot_harness(args.vepo))
        elif sc == "rollforward_scale":
            all_checks.extend(scenario_rollforward_scale(args.vepo, args.scale_files))
        elif sc == "semantic_merge":
            all_checks.extend(scenario_semantic_merge(args.vepo))
        elif sc == "speculative_queue":
            all_checks.extend(scenario_speculative_queue(args.vepo))
        elif sc == "direct_mode_mcp":
            all_checks.extend(scenario_direct_mode_mcp(args.vepo))
        elif sc == "isolation_security":
            all_checks.extend(scenario_isolation_security(args.vepo))
        elif sc == "live_preview":
            all_checks.extend(scenario_live_preview(args.vepo))
        elif sc == "head_to_head":
            res, head_to_head_data = scenario_head_to_head(args.vepo, args.agents, args.dep_files)
            all_checks.extend(res)
        elif sc == "real_repo" and args.real_repo:
            all_checks.extend(scenario_real_repo(args.vepo, args.real_repo))
        else:
            print(f"   (unknown or skipped scenario: {sc})")

    flat_metrics: dict[str, Any] = {}
    for c in all_checks:
        flat_metrics.update(c.metrics)
        mark = "PASS" if c.passed else "FAIL"
        print(f"   [{mark}] {c.scenario}::{c.name} ({fmt_ms(c.duration_ms)}) — {c.detail}")

    passed = sum(1 for c in all_checks if c.passed)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "git_sha": sha.strip(),
        "platform": f"{platform.system()} {platform.machine()}",
        "passed": passed,
        "total": len(all_checks),
        "load": bench_guard.record(),
        "metrics": flat_metrics,
        "checks": [asdict(c) for c in all_checks],
        "head_to_head": head_to_head_data,
    }

    baseline_data = None
    if args.baseline and args.baseline.is_file():
        try:
            baseline_data = json.loads(args.baseline.read_text())
        except Exception:
            pass

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / "latest.json"
    md_path = args.out_dir / "latest.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n")
    md_path.write_text(render_markdown(report, baseline_data))

    print(f"\n=== Result: {passed}/{len(all_checks)} passed ===")
    print(f"Reports written to:\n  - {md_path}\n  - {json_path}")
    return 0 if passed == len(all_checks) else 1


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("dogfood_suite", main, own_load=4))
