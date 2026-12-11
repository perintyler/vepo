#!/usr/bin/env python3
"""
On-demand Live QA Suite for `vepo` against the REAL installed `codex` CLI binary.

Battle-tests transparent Codex shim workflows, multi-file AST capture, parallel
same-file Codex agents + semantic composition + speculative land queue, utility
passthrough & failed-run auto-drop, `scripts/vepo-codex`, and manual warm slots.

Safety & Isolation:
  - Always runs inside a fresh `tempfile.TemporaryDirectory(prefix="vepo-codex-live-qa-")`.
  - Uses a temporary `--shim-dir`, isolated `VEPO_SKELETON_DIR`, and isolated `VEPO_INDEX_DIR`.
  - NEVER modifies `~/.local/bin/codex` or `~/.codex/` (passes `--ephemeral` to `codex exec`).
  - Automatically cleans up all temporary directories on exit.

Usage:
  python3 scripts/codex_live_qa.py
  python3 scripts/codex_live_qa.py --only s1_shim_single_edit_and_land,s4_shim_failed_and_utility_passthrough
  python3 scripts/codex_live_qa.py --model gpt-5.6-luna --reasoning-effort low
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


REPO_ROOT = Path(__file__).resolve().parent.parent
VEPO_CODEX_SCRIPT = REPO_ROOT / "scripts" / "vepo-codex"


@dataclass(frozen=True)
class Config:
    vepo_bin: Path
    codex_bin: Path
    model: str
    reasoning_effort: str
    timeout_s: float = 180.0


@dataclass
class ScenarioResult:
    name: str
    passed: bool
    duration_s: float
    detail: str
    notes: list[str] = field(default_factory=list)


class CheckError(AssertionError):
    """Raised when a scenario assertion fails with actionable diagnostic context."""


def snippet(text: str, limit: int = 500) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + f"... <truncated {len(cleaned) - limit} chars>"


def run_cmd(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout_s: float = 180.0,
) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout_s,
    )
    dt = time.perf_counter() - t0
    return proc.returncode, proc.stdout, proc.stderr, dt


def require_ok(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    label: str,
    timeout_s: float = 180.0,
) -> tuple[str, str, float]:
    rc, out, err, dt = run_cmd(cmd, cwd, env, timeout_s=timeout_s)
    if rc != 0:
        raise CheckError(
            f"{label} failed (rc={rc})\n"
            f"  cmd:    {' '.join(cmd)}\n"
            f"  stdout: {snippet(out)}\n"
            f"  stderr: {snippet(err)}"
        )
    return out, err, dt


def make_env(
    sandbox_root: Path,
    cfg: Config,
    *,
    shim_dir: Path | None = None,
    extra: dict[str, str] | None = None,
) -> dict[str, str]:
    env = os.environ.copy()
    # Strip ambient vepo overrides so host shell state never leaks into QA runs.
    for key in ("VEPO_NO_SHIM", "VEPO_TASK", "VEPO_SLOT", "VEPO_SLOT_DIR"):
        env.pop(key, None)

    skeleton_dir = sandbox_root / "skeletons"
    index_dir = sandbox_root / "index"
    skeleton_dir.mkdir(parents=True, exist_ok=True)
    index_dir.mkdir(parents=True, exist_ok=True)

    env["VEPO_SKELETON_DIR"] = str(skeleton_dir)
    env["VEPO_INDEX_DIR"] = str(index_dir)
    env["VEPO_BIN"] = str(cfg.vepo_bin)
    env["VEPO_REAL_CODEX"] = str(cfg.codex_bin)
    env["CODEX_BIN"] = str(cfg.codex_bin)

    base_path = env.get("PATH", "")
    if shim_dir is not None:
        env["PATH"] = f"{shim_dir}:{base_path}" if base_path else str(shim_dir)

    if extra:
        env.update(extra)
    return env


def init_git_repo(repo_dir: Path, files: dict[str, str], env: dict[str, str]) -> None:
    repo_dir.mkdir(parents=True, exist_ok=True)
    require_ok(["git", "init", "-b", "main", "-q"], repo_dir, env, "git init")
    require_ok(["git", "config", "user.email", "codex-qa@vepo.local"], repo_dir, env, "git config email")
    require_ok(["git", "config", "user.name", "Vepo Codex QA"], repo_dir, env, "git config name")
    for rel_path, content in files.items():
        target = repo_dir / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    require_ok(["git", "add", "-A"], repo_dir, env, "git add")
    require_ok(["git", "commit", "-q", "-m", "initial fixture"], repo_dir, env, "git commit")


def codex_exec_args(cfg: Config, prompt: str) -> list[str]:
    return [
        "exec",
        "-m",
        cfg.model,
        "-c",
        f'model_reasoning_effort="{cfg.reasoning_effort}"',
        "--sandbox",
        "workspace-write",
        "--ephemeral",
        prompt,
    ]


def list_deltas(repo_dir: Path, cfg: Config, env: dict[str, str]) -> list[str]:
    out, _, _ = require_ok([str(cfg.vepo_bin), "list"], repo_dir, env, "vepo list")
    deltas: list[str] = []
    for line in out.splitlines():
        s = line.strip()
        if not s or s == "(no deltas)":
            continue
        deltas.append(s.split()[0])
    return deltas


def setup_repo_with_shim(
    sandbox_root: Path,
    cfg: Config,
    files: dict[str, str],
) -> tuple[Path, Path, dict[str, str]]:
    repo_dir = sandbox_root / "repo"
    shim_dir = sandbox_root / "bin"
    shim_dir.mkdir(parents=True, exist_ok=True)

    env = make_env(sandbox_root, cfg, shim_dir=shim_dir)
    init_git_repo(repo_dir, files, env)
    require_ok([str(cfg.vepo_bin), "init"], repo_dir, env, "vepo init")
    require_ok(
        [str(cfg.vepo_bin), "setup", "codex", "--shim-dir", str(shim_dir)],
        repo_dir,
        env,
        "vepo setup codex",
    )
    shim_path = shim_dir / "codex"
    if not shim_path.is_file() or not os.access(shim_path, os.X_OK):
        raise CheckError(f"Expected executable shim at {shim_path}")
    return repo_dir, shim_dir, env


# ---------------------------------------------------------------------------
# Scenario 1: Single edit through transparent shim -> Tier-1 AST diff -> land
# ---------------------------------------------------------------------------
def s1_shim_single_edit_and_land(sandbox_root: Path, cfg: Config) -> tuple[str, list[str]]:
    math_ts = (
        "export function add(a: number, b: number): number {\n"
        "  return a + b;\n"
        "}\n\n"
        "export function subtract(a: number, b: number): number {\n"
        "  return a - b;\n"
        "}\n"
    )
    test_mjs = (
        'import assert from "node:assert/strict";\n'
        'import * as math from "./math.ts";\n\n'
        "assert.equal(math.add(2, 3), 5);\n"
        "assert.equal(math.subtract(5, 2), 3);\n"
        'assert.equal(typeof math.multiply, "function", "multiply must be exported");\n'
        "assert.equal(math.multiply(3, 4), 12);\n"
        'console.log("s1 math.test.mjs OK");\n'
    )

    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": math_ts, "math.test.mjs": test_mjs},
    )

    task = "cx-s1"
    run_env = dict(env, VEPO_TASK=task)
    prompt = (
        "Edit math.ts to add and export the following TypeScript function: "
        "`export function multiply(a: number, b: number): number { return a * b; }`. "
        "Keep existing functions intact. Do not edit math.test.mjs and do not run git commands."
    )
    _, codex_err, codex_dt = require_ok(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, prompt)],
        repo_dir,
        run_env,
        "codex exec (s1)",
        timeout_s=cfg.timeout_s,
    )

    # 1. Host tree must remain untouched.
    host_math = (repo_dir / "math.ts").read_text(encoding="utf-8")
    if host_math != math_ts:
        raise CheckError("Host math.ts was modified before `vepo land`!")

    # 2. Delta captured with Tier-1 AST op in `vepo diff`.
    diff_out, _, _ = require_ok([str(cfg.vepo_bin), "diff", task], repo_dir, env, "vepo diff cx-s1")
    if "[T1] math.ts ::" not in diff_out:
        raise CheckError(f"Expected Tier-1 AST op `[T1] math.ts ::` in `vepo diff`, got:\n{snippet(diff_out, 800)}")
    if "multiply" not in diff_out:
        raise CheckError(f"Expected `multiply` in `vepo diff`, got:\n{snippet(diff_out, 800)}")

    # 3. Land delta and verify with node math.test.mjs.
    require_ok([str(cfg.vepo_bin), "land", task], repo_dir, env, "vepo land cx-s1")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s1)")

    notes = [
        f"codex_exec={codex_dt:.2f}s",
        "host_untouched_before_land=true",
        "tier1_ast_diff=true",
        f"node_test={test_out.strip()}",
    ]
    if "[vepo] saved Codex session" in codex_err:
        notes.append("shim_banner=ok")
    return "shim captured Tier-1 AST edit, host untouched, landed & passed node test", notes


# ---------------------------------------------------------------------------
# Scenario 2: Multi-file edit + new file + delete + `vepo run -- git ls-files`
# ---------------------------------------------------------------------------
def s2_shim_multifile_new_delete_git_ls(sandbox_root: Path, cfg: Config) -> tuple[str, list[str]]:
    math_ts = (
        "export function add(a: number, b: number): number {\n"
        "  return a + b;\n"
        "}\n"
    )
    legacy_txt = "legacy file scheduled for removal\n"
    test_mjs = (
        'import assert from "node:assert/strict";\n'
        'import { add, doubleAdd } from "./math.ts";\n\n'
        "assert.equal(add(2, 3), 5);\n"
        "assert.equal(doubleAdd(2, 3), 10);\n"
        'console.log("s2 math.test.mjs OK");\n'
    )

    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": math_ts, "legacy.txt": legacy_txt, "math.test.mjs": test_mjs},
    )

    task = "cx-s2"
    run_env = dict(env, VEPO_TASK=task)
    prompt = (
        "Make these exact 3 file changes in the repository:\n"
        "1. Create a new file `src/helper.ts` with:\n"
        "   `export function scale(n: number, factor: number): number { return n * factor; }`\n"
        "2. Edit `math.ts` to import `{ scale }` from `'./src/helper.ts'` and export:\n"
        "   `export function doubleAdd(a: number, b: number): number { return scale(add(a, b), 2); }`\n"
        "3. Delete the file `legacy.txt`.\n"
        "Do not edit `math.test.mjs` and do not run any git commands."
    )
    _, _, codex_dt = require_ok(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, prompt)],
        repo_dir,
        run_env,
        "codex exec (s2)",
        timeout_s=cfg.timeout_s,
    )

    # Host tree must remain untouched.
    if (repo_dir / "src" / "helper.ts").exists():
        raise CheckError("Host unexpectedly contains src/helper.ts before landing")
    if not (repo_dir / "legacy.txt").exists():
        raise CheckError("Host unexpectedly deleted legacy.txt before landing")
    if (repo_dir / "math.ts").read_text(encoding="utf-8") != math_ts:
        raise CheckError("Host math.ts was modified before landing")

    # Verify `vepo run <delta> -- git ls-files` includes `src/helper.ts`.
    ls_out, _, _ = require_ok(
        [str(cfg.vepo_bin), "run", task, "--", "git", "ls-files"],
        repo_dir,
        env,
        "vepo run cx-s2 -- git ls-files",
    )
    listed_files = {line.strip() for line in ls_out.splitlines() if line.strip()}
    if "src/helper.ts" not in listed_files:
        raise CheckError(
            f"`vepo run {task} -- git ls-files` did not include `src/helper.ts`; got: {sorted(listed_files)}"
        )

    # Land and verify all 3 changes + node test on host.
    require_ok([str(cfg.vepo_bin), "land", task], repo_dir, env, "vepo land cx-s2")
    if not (repo_dir / "src" / "helper.ts").is_file():
        raise CheckError("src/helper.ts missing after `vepo land`")
    if (repo_dir / "legacy.txt").exists():
        raise CheckError("legacy.txt still exists after `vepo land`")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s2)")

    notes = [
        f"codex_exec={codex_dt:.2f}s",
        "git_ls_files_has_src_helper_ts=true",
        "legacy_deleted=true",
        f"node_test={test_out.strip()}",
    ]
    return "new file + edit + delete captured, `git ls-files` sees src/helper.ts, landed & tested", notes


# ---------------------------------------------------------------------------
# Scenario 3: Two parallel real `codex exec` on same file -> compose -> queue
# ---------------------------------------------------------------------------
def s3_parallel_codex_same_file_compose_queue(sandbox_root: Path, cfg: Config) -> tuple[str, list[str]]:
    math_ts = (
        "export function greet(name: string): string {\n"
        "  return `hello ${name}`;\n"
        "}\n\n"
        "export function add(a: number, b: number): number {\n"
        "  return a + b;\n"
        "}\n\n"
        "export function farewell(name: string): string {\n"
        "  return `bye ${name}`;\n"
        "}\n"
    )
    test_mjs = (
        'import assert from "node:assert/strict";\n'
        'import { greet, add, farewell } from "./math.ts";\n\n'
        'assert.equal(greet("vepo"), "HELLO VEPO!");\n'
        "assert.equal(add(2, 3), 5);\n"
        'assert.equal(farewell("vepo"), "GOODBYE VEPO!");\n'
        'console.log("s3 math.test.mjs OK");\n'
    )

    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": math_ts, "math.test.mjs": test_mjs},
    )

    prompt_a = (
        "In math.ts, update ONLY the `greet` function so it returns "
        "`HELLO ${name.toUpperCase()}!` (using a template literal). "
        "Do not modify `add`, `farewell`, or any other file. Do not run git commands."
    )
    prompt_b = (
        "In math.ts, update ONLY the `farewell` function so it returns "
        "`GOODBYE ${name.toUpperCase()}!` (using a template literal). "
        "Do not modify `greet`, `add`, or any other file. Do not run git commands."
    )

    env_a = dict(env, VEPO_TASK="cx-a")
    env_b = dict(env, VEPO_TASK="cx-b")

    t0 = time.perf_counter()
    proc_a = subprocess.Popen(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, prompt_a)],
        cwd=str(repo_dir),
        env=env_a,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    proc_b = subprocess.Popen(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, prompt_b)],
        cwd=str(repo_dir),
        env=env_b,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    try:
        out_a, err_a = proc_a.communicate(timeout=cfg.timeout_s)
        out_b, err_b = proc_b.communicate(timeout=cfg.timeout_s)
    except subprocess.TimeoutExpired:
        proc_a.kill()
        proc_b.kill()
        proc_a.communicate()
        proc_b.communicate()
        raise CheckError(f"Parallel codex exec timed out after {cfg.timeout_s}s")
    parallel_dt = time.perf_counter() - t0

    if proc_a.returncode != 0:
        raise CheckError(
            f"Parallel codex cx-a failed (rc={proc_a.returncode})\n"
            f"  stdout: {snippet(out_a)}\n  stderr: {snippet(err_a)}"
        )
    if proc_b.returncode != 0:
        raise CheckError(
            f"Parallel codex cx-b failed (rc={proc_b.returncode})\n"
            f"  stdout: {snippet(out_b)}\n  stderr: {snippet(err_b)}"
        )

    # Host math.ts must remain untouched.
    if (repo_dir / "math.ts").read_text(encoding="utf-8") != math_ts:
        raise CheckError("Host math.ts was modified during parallel Codex runs!")

    deltas = list_deltas(repo_dir, cfg, env)
    for expected in ("cx-a", "cx-b"):
        if expected not in deltas:
            raise CheckError(f"Expected delta `{expected}` in `vepo list`, got: {deltas}")

    # Compose with zero conflicts.
    require_ok(
        [str(cfg.vepo_bin), "compose", "cx-a", "cx-b", "--as", "combined", "--fail-on-conflict"],
        repo_dir,
        env,
        "vepo compose cx-a cx-b --as combined",
    )
    conf_out, _, _ = require_ok(
        [str(cfg.vepo_bin), "conflicts", "combined", "--json"],
        repo_dir,
        env,
        "vepo conflicts combined --json",
    )
    conflicts = json.loads(conf_out)
    if conflicts:
        raise CheckError(f"Expected 0 conflicts on `combined`, got {len(conflicts)}: {conflicts}")

    # Speculative land queue verifies and lands both cleanly.
    require_ok(
        [str(cfg.vepo_bin), "queue", "--land", "cx-a", "cx-b", "--", "node", "math.test.mjs"],
        repo_dir,
        env,
        "vepo queue --land cx-a cx-b -- node math.test.mjs",
    )
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s3)")

    notes = [
        f"parallel_wall={parallel_dt:.2f}s",
        "compose_conflicts=0",
        "queue_land=ok",
        f"node_test={test_out.strip()}",
    ]
    return "2 concurrent Codex agents edited same math.ts -> 0 conflicts -> queue landed", notes


# ---------------------------------------------------------------------------
# Scenario 4: Utility passthrough + failed run exit code & auto-drop
# ---------------------------------------------------------------------------
def s4_shim_failed_and_utility_passthrough(sandbox_root: Path, cfg: Config) -> tuple[str, list[str]]:
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"README.md": "# vepo codex live qa\n"},
    )

    # Part A: Utility subcommand `codex features list` must pass through without creating a delta.
    util_env = dict(env, VEPO_TASK="cx-util")
    feat_out, _, util_dt = require_ok(
        [str(shim_dir / "codex"), "features", "list"],
        repo_dir,
        util_env,
        "codex features list (passthrough)",
        timeout_s=30.0,
    )
    if not feat_out.strip():
        raise CheckError("Expected non-empty output from `codex features list`")

    deltas_after_util = list_deltas(repo_dir, cfg, env)
    if deltas_after_util:
        raise CheckError(f"Utility passthrough created unexpected deltas: {deltas_after_util}")

    # Part B: Failing `codex exec` must propagate non-zero exit code AND auto-drop 0-op delta.
    fail_env = dict(env, VEPO_TASK="cx-fail")
    rc, fail_out, fail_err, fail_dt = run_cmd(
        [str(shim_dir / "codex"), "exec", "-m", "nonexistent-model-xyz", "--ephemeral", "hi"],
        repo_dir,
        fail_env,
        timeout_s=60.0,
    )
    if rc == 0:
        raise CheckError(
            f"Expected non-zero exit code for nonexistent model, got rc=0\n"
            f"  stdout: {snippet(fail_out)}\n  stderr: {snippet(fail_err)}"
        )

    deltas_after_fail = list_deltas(repo_dir, cfg, env)
    if deltas_after_fail:
        raise CheckError(
            f"Failed 0-op codex exec was not auto-dropped; `vepo list` contains: {deltas_after_fail}"
        )

    notes = [
        f"features_list={util_dt:.2f}s (0 deltas)",
        f"bad_model_rc={rc} ({fail_dt:.2f}s, 0 deltas)",
    ]
    return "utility passthrough clean; failing exec propagated rc!=0 and auto-dropped delta", notes


# ---------------------------------------------------------------------------
# Scenario 5: `scripts/vepo-codex` + manual `vepo slot create/sync/remove`
# ---------------------------------------------------------------------------
def s5_vepo_codex_and_manual_slot_sync(sandbox_root: Path, cfg: Config) -> tuple[str, list[str]]:
    if not VEPO_CODEX_SCRIPT.is_file():
        raise CheckError(f"Missing helper script: {VEPO_CODEX_SCRIPT}")

    math_ts = (
        "export function add(a: number, b: number): number {\n"
        "  return a + b;\n"
        "}\n"
    )
    test_mjs = (
        'import assert from "node:assert/strict";\n'
        'import { add, triple, quadruple } from "./math.ts";\n\n'
        "assert.equal(add(1, 2), 3);\n"
        "assert.equal(triple(4), 12);\n"
        "assert.equal(quadruple(4), 16);\n"
        'console.log("s5 math.test.mjs OK");\n'
    )

    repo_dir = sandbox_root / "repo"
    env = make_env(sandbox_root, cfg, shim_dir=None)
    init_git_repo(repo_dir, {"math.ts": math_ts, "math.test.mjs": test_mjs}, env)
    require_ok([str(cfg.vepo_bin), "init"], repo_dir, env, "vepo init (s5)")

    # Part A: `scripts/vepo-codex` wrapper with real `codex`.
    prompt_wrapper = (
        "Edit math.ts to add and export: "
        "`export function triple(n: number): number { return n * 3; }`. "
        "Keep existing functions intact. Do not edit math.test.mjs and do not run git commands."
    )
    _, _, wrap_dt = require_ok(
        [
            str(VEPO_CODEX_SCRIPT),
            "cx-wrapper",
            "--exec",
            "--",
            *codex_exec_args(cfg, prompt_wrapper)[1:],  # `vepo-codex --exec` supplies `exec -C "$SLOT"`
        ],
        repo_dir,
        env,
        "scripts/vepo-codex cx-wrapper",
        timeout_s=cfg.timeout_s,
    )

    if (repo_dir / "math.ts").read_text(encoding="utf-8") != math_ts:
        raise CheckError("Host math.ts was modified by scripts/vepo-codex!")
    wrap_diff, _, _ = require_ok([str(cfg.vepo_bin), "diff", "cx-wrapper"], repo_dir, env, "vepo diff cx-wrapper")
    if "triple" not in wrap_diff:
        raise CheckError(f"Expected `triple` in `vepo diff cx-wrapper`, got:\n{snippet(wrap_diff, 800)}")

    # Part B: Manual `vepo slot create` + `codex exec -C "$SLOT"` + live `vepo slot sync` + `vepo slot remove`.
    slot_out, _, _ = require_ok(
        [str(cfg.vepo_bin), "slot", "create", "cx-manual", "--from", "cx-wrapper"],
        repo_dir,
        env,
        "vepo slot create cx-manual",
    )
    slot_dir = Path(slot_out.strip().splitlines()[-1].strip())
    if not slot_dir.is_dir():
        raise CheckError(f"Created slot directory does not exist: {slot_dir}")

    prompt_manual = (
        "Edit math.ts to add and export: "
        "`export function quadruple(n: number): number { return n * 4; }`. "
        "Keep existing functions (`add` and `triple`) intact. Do not edit math.test.mjs and do not run git commands."
    )
    _, _, manual_dt = require_ok(
        [str(cfg.codex_bin), "exec", "-C", str(slot_dir), *codex_exec_args(cfg, prompt_manual)[1:]],
        repo_dir,
        env,
        "codex exec -C <slot> (s5)",
        timeout_s=cfg.timeout_s,
    )

    # Live sync while slot is still active.
    require_ok([str(cfg.vepo_bin), "slot", "sync", "cx-manual"], repo_dir, env, "vepo slot sync cx-manual")
    synced_diff, _, _ = require_ok(
        [str(cfg.vepo_bin), "diff", "cx-manual"],
        repo_dir,
        env,
        "vepo diff cx-manual (after live sync)",
    )
    if "quadruple" not in synced_diff or "triple" not in synced_diff:
        raise CheckError(
            f"Expected both `triple` and `quadruple` after live `vepo slot sync`, got:\n{snippet(synced_diff, 800)}"
        )

    # Remove slot and verify it is released.
    require_ok([str(cfg.vepo_bin), "slot", "remove", "cx-manual"], repo_dir, env, "vepo slot remove cx-manual")
    ls_slots, _, _ = require_ok([str(cfg.vepo_bin), "slot", "ls"], repo_dir, env, "vepo slot ls")
    if "cx-manual" in ls_slots:
        raise CheckError(f"cx-manual still listed in `vepo slot ls` after remove:\n{ls_slots}")

    # Land cx-manual and verify both wrapper + manual edits work together.
    require_ok([str(cfg.vepo_bin), "land", "cx-manual"], repo_dir, env, "vepo land cx-manual")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s5)")

    notes = [
        f"vepo_codex={wrap_dt:.2f}s",
        f"manual_slot_codex={manual_dt:.2f}s",
        "live_slot_sync=ok",
        "slot_removed=ok",
        f"node_test={test_out.strip()}",
    ]
    return "vepo-codex wrapper + manual slot create/sync/remove all verified & landed", notes


SCENARIOS: list[tuple[str, Callable[[Path, Config], tuple[str, list[str]]]]] = [
    ("s1_shim_single_edit_and_land", s1_shim_single_edit_and_land),
    ("s2_shim_multifile_new_delete_git_ls", s2_shim_multifile_new_delete_git_ls),
    ("s3_parallel_codex_same_file_compose_queue", s3_parallel_codex_same_file_compose_queue),
    ("s4_shim_failed_and_utility_passthrough", s4_shim_failed_and_utility_passthrough),
    ("s5_vepo_codex_and_manual_slot_sync", s5_vepo_codex_and_manual_slot_sync),
]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_vepo = str((REPO_ROOT / "target" / "release" / "vepo").resolve())
    default_codex = shutil.which("codex")
    default_model = os.environ.get("VEPO_CODEX_QA_MODEL", "gpt-5.6-luna")

    parser = argparse.ArgumentParser(
        description="On-demand live QA suite battle-testing `vepo` against the real `codex` CLI binary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--vepo",
        default=default_vepo,
        help="Path to the `vepo` binary (resolved to an absolute path).",
    )
    parser.add_argument(
        "--codex",
        default=default_codex,
        help="Path to the real `codex` CLI binary (defaults to `shutil.which('codex')`).",
    )
    parser.add_argument(
        "--model",
        default=default_model,
        help="Codex model to use (overridable via VEPO_CODEX_QA_MODEL).",
    )
    parser.add_argument(
        "--reasoning-effort",
        default="low",
        help="Codex `model_reasoning_effort` config value.",
    )
    parser.add_argument(
        "--only",
        default="",
        help=(
            "Comma-separated scenario names to run. Available: "
            + ", ".join(name for name, _ in SCENARIOS)
        ),
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=180.0,
        help="Per-command timeout in seconds.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    vepo_bin = Path(args.vepo).expanduser().resolve()
    if not vepo_bin.is_file() or not os.access(vepo_bin, os.X_OK):
        print(f"ERROR: vepo binary not found or not executable: {vepo_bin}", file=sys.stderr)
        return 2

    if not args.codex:
        print("ERROR: `codex` binary not found on PATH; pass --codex <path>", file=sys.stderr)
        return 2
    codex_bin = Path(args.codex).expanduser().resolve()
    if not codex_bin.is_file() or not os.access(codex_bin, os.X_OK):
        print(f"ERROR: codex binary not found or not executable: {codex_bin}", file=sys.stderr)
        return 2

    scenario_map = dict(SCENARIOS)
    if args.only.strip():
        requested = [s.strip() for s in args.only.split(",") if s.strip()]
        unknown = [s for s in requested if s not in scenario_map]
        if unknown:
            print(
                f"ERROR: unknown scenario(s): {', '.join(unknown)}\n"
                f"Available: {', '.join(scenario_map)}",
                file=sys.stderr,
            )
            return 2
        selected = [(name, scenario_map[name]) for name in requested]
    else:
        selected = list(SCENARIOS)

    cfg = Config(
        vepo_bin=vepo_bin,
        codex_bin=codex_bin,
        model=args.model,
        reasoning_effort=args.reasoning_effort,
        timeout_s=args.timeout,
    )

    print("vepo Live Codex QA Suite")
    print(f"  vepo:             {cfg.vepo_bin}")
    print(f"  codex:            {cfg.codex_bin}")
    print(f"  model:            {cfg.model} (reasoning_effort={cfg.reasoning_effort})")
    print(f"  scenarios:        {len(selected)}/{len(SCENARIOS)}")
    print()

    results: list[ScenarioResult] = []
    suite_t0 = time.perf_counter()

    with tempfile.TemporaryDirectory(prefix="vepo-codex-live-qa-") as tmp_root_str:
        tmp_root = Path(tmp_root_str)
        for name, fn in selected:
            sandbox_root = tmp_root / name
            sandbox_root.mkdir(parents=True, exist_ok=True)
            print(f"==> Running {name} ...", flush=True)
            t0 = time.perf_counter()
            try:
                detail, notes = fn(sandbox_root, cfg)
                dt = time.perf_counter() - t0
                res = ScenarioResult(name=name, passed=True, duration_s=dt, detail=detail, notes=notes)
            except Exception as exc:
                dt = time.perf_counter() - t0
                res = ScenarioResult(name=name, passed=False, duration_s=dt, detail=str(exc))
            results.append(res)

            tag = "PASS" if res.passed else "FAIL"
            print(f"  [{tag}] {res.name} ({res.duration_s:.2f}s) — {res.detail}")
            for note in res.notes:
                print(f"         • {note}")
            print(flush=True)

    total_dt = time.perf_counter() - suite_t0
    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count

    print("=" * 72)
    print(f"Summary: {passed_count}/{len(results)} passed, {failed_count} failed in {total_dt:.2f}s")
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        first_line = r.detail.splitlines()[0] if r.detail else ""
        print(f"  [{status}] {r.name:<44} {r.duration_s:6.2f}s  {first_line}")
    print("=" * 72)

    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
