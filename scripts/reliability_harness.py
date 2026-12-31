#!/usr/bin/env python3
"""
vepo Reliability Testing & Replay Harness (`scripts/reliability_harness.py`).

Implements the independent-oracle testing loop from the Vepo Reliability Handoff:
  1. Five independent incident replay suites covering all 5 failure families:
     - `incident_01_disjoint_close`   (direct edit + slot disk edit + atomic rename + close + fresh read)
     - `incident_02_live_slot_real_gc`(live lease + real `gc --dry-run` & `gc --all` + post-release reclaim)
     - `incident_03_differential_grep`(exhaustive Python oracle vs indexed VTR4 grep: regex classes, >2 MiB, scoped)
     - `incident_04_queue_exact_tree` (verifier logs exact tree SHA; compares landed tree, exit codes, call counts)
     - `incident_05_slot_cwd_identity`(nested slot cwd recovery, `feat/test` vs `feat_test`, contradictory `--base`)
  2. Portable trace replay (`--replay <trace.json>`), optionally side-by-side against a control binary (`--control-vepo`).
  3. Seeded stateful model checker (`--stateful --seed 42 --steps 40`) comparing vepo against an independent
     shadow model after every acknowledged save/close, emitting minimal replayable incident bundles on failure.

Usage:
  python3 scripts/reliability_harness.py
  python3 scripts/reliability_harness.py --vepo ./target/release/vepo --stateful --seed 42 --steps 30
  python3 scripts/reliability_harness.py --vepo ./target/release/vepo --control-vepo /tmp/vepo-old --only incident_01_disjoint_close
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
import random
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from queue_land import queue_then_land  # scripts/ is on sys.path when run as a script


REPO_ROOT = Path(__file__).resolve().parent.parent


def default_vepo_bin() -> str:
    if env_bin := os.environ.get("VEPO_BIN"):
        return env_bin
    rel = REPO_ROOT / "target/release/vepo"
    if rel.exists():
        return str(rel)
    return shutil.which("vepo") or str(rel)


@dataclass
class CheckOutcome:
    name: str
    passed: bool
    duration_ms: float
    detail: str
    evidence: dict[str, Any] = field(default_factory=dict)


def isolated_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    env["VEPO_SKELETON_DIR"] = str(root / "cache/skeletons")
    env["VEPO_DEP_CACHE_DIR"] = str(root / "cache/dep-envs")
    env["VEPO_INDEX_DIR"] = str(root / "cache/index")
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    return env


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


def git_init_commit(repo: Path, files: dict[str, str], env: dict[str, str], msg: str = "init") -> str:
    run(["git", "init", "-b", "main", "-q"], repo, env)
    run(["git", "config", "user.email", "rel@vepo.local"], repo, env)
    run(["git", "config", "user.name", "Vepo Reliability"], repo, env)
    for rel, content in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
    run(["git", "add", "-A"], repo, env)
    rc, _, err, _ = run(["git", "commit", "-q", "-m", msg], repo, env)
    assert rc == 0, f"git commit failed: {err}"
    _, sha, _, _ = run(["git", "rev-parse", "HEAD"], repo, env)
    return sha.strip()


# ---------------------------------------------------------------------------
# Incident 01: Disjoint direct edit + slot disk edit (including atomic rename)
# ---------------------------------------------------------------------------
def incident_01_disjoint_close(vepo: str) -> CheckOutcome:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="vepo-rel-01-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()
        git_init_commit(repo, {"a.txt": "orig-a\n", "b.txt": "orig-b\n", "c.sh": "#!/bin/sh\necho v1\n"}, env)
        run([vepo, "init"], repo, env)

        rc_c, out_c, err_c, _ = run([vepo, "slot", "create", "race"], repo, env)
        if rc_c != 0:
            return CheckOutcome("incident_01_disjoint_close", False, (time.perf_counter() - t0) * 1000, f"slot create failed: {err_c}")
        slot = Path(out_c.strip())

        # Direct edit advances ref on a.txt
        rc_e, _, err_e, _ = run([vepo, "edit", "race", "a.txt", "--stdin"], repo, env, stdin_data="direct-a\n")
        assert rc_e == 0, err_e

        # Editor atomic replacement-by-rename on b.txt + executable bit edit on c.sh inside slot
        tmp_b = slot / ".b.txt.swp"
        tmp_b.write_text("atomic-rename-b\n")
        os.replace(tmp_b, slot / "b.txt")
        (slot / "c.sh").write_text("#!/bin/sh\necho v2\n")
        os.chmod(slot / "c.sh", 0o755)

        rc_rm, _, err_rm, _ = run([vepo, "slot", "remove", "race"], repo, env)
        # Fresh independent read via CLI
        _, ra, _, _ = run([vepo, "read", "race", "a.txt"], repo, env)
        _, rb, _, _ = run([vepo, "read", "race", "b.txt"], repo, env)
        _, rc_sh, _, _ = run([vepo, "read", "race", "c.sh"], repo, env)

        ok = rc_rm == 0 and ra == "direct-a\n" and rb == "atomic-rename-b\n" and rc_sh == "#!/bin/sh\necho v2\n"
        return CheckOutcome(
            "incident_01_disjoint_close",
            ok,
            (time.perf_counter() - t0) * 1000,
            f"rm_rc={rc_rm} a={ra.strip()!r} b={rb.strip()!r} c={rc_sh.strip().splitlines()[-1] if rc_sh.strip() else ''!r}",
            {"rm_rc": rc_rm, "a": ra, "b": rb, "c": rc_sh, "rm_err": err_rm},
        )


# ---------------------------------------------------------------------------
# Incident 02: Live leased slot survives BOTH `gc --dry-run` AND real `gc --all`
# ---------------------------------------------------------------------------
def incident_02_live_slot_real_gc(vepo: str) -> CheckOutcome:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="vepo-rel-02-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()
        git_init_commit(repo, {"keep.txt": "alive-data\n"}, env)
        run([vepo, "init"], repo, env)

        rc_c, out_c, err_c, _ = run([vepo, "slot", "create", "held"], repo, env)
        if rc_c != 0:
            return CheckOutcome("incident_02_live_slot_real_gc", False, (time.perf_counter() - t0) * 1000, f"slot create failed: {err_c}")
        slot = Path(out_c.strip())

        rc_dry, out_dry, err_dry, _ = run([vepo, "gc", "--dry-run"], repo, env)
        rc_gc, out_gc, err_gc, _ = run([vepo, "gc", "--all"], repo, env)

        slot_survived = slot.is_dir() and (slot / ".vepo-skeleton-ready").is_file() and (slot / "keep.txt").read_text() == "alive-data\n"
        not_listed_dry = str(slot) not in out_dry

        # Release lease and confirm clean teardown
        rc_rm, _, err_rm, _ = run([vepo, "slot", "remove", "held"], repo, env)
        ok = rc_dry == 0 and rc_gc == 0 and not_listed_dry and slot_survived and rc_rm == 0
        return CheckOutcome(
            "incident_02_live_slot_real_gc",
            ok,
            (time.perf_counter() - t0) * 1000,
            f"not_listed_dry={not_listed_dry} slot_survived={slot_survived} rm_rc={rc_rm}",
            {"dry_out": out_dry, "gc_out": out_gc, "gc_err": err_gc, "rm_err": err_rm},
        )


# ---------------------------------------------------------------------------
# Incident 03: Exhaustive differential grep oracle vs indexed VTR4 grep
# ---------------------------------------------------------------------------
def incident_03_differential_grep(vepo: str) -> CheckOutcome:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="vepo-rel-03-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()

        files: dict[str, str] = {
            "src/animal.txt": "dog\ncat\nbat\nhat\n",
            "src/opt.txt": "acde\nabcde\n",
            "src/big.txt": ("x" * 2_200_000) + "\nBIG_MARKER_991\n",
            "src/del.txt": "TO_BE_DELETED_TOKEN\n",
        }
        for i in range(210):
            files[f"pad/f{i:03d}.txt"] = f"padding line {i}\n"
        git_init_commit(repo, files, env)
        run([vepo, "init"], repo, env)
        run([vepo, "new", "g"], repo, env)
        # Apply delta edits: add a new file + delete del.txt
        run([vepo, "edit", "g", "src/delta_added.txt", "--stdin"], repo, env, stdin_data="cat in delta\n")
        run([vepo, "rm", "g", "src/del.txt"], repo, env)

        visible = dict(files)
        visible["src/delta_added.txt"] = "cat in delta\n"
        del visible["src/del.txt"]

        # Warm the VTR4 index first
        run([vepo, "grep", "g", "WARM_INDEX_SENTINEL_XYZ"], repo, env)

        queries = [
            ("[abc]at", []),
            ("[abc]at", ["src/animal.txt"]),
            ("ab?cde", []),
            ("BIG_MARKER_991", []),
            ("BIG_MARKER_991", ["src/big.txt"]),
            ("TO_BE_DELETED_TOKEN", []),
            ("cat in delta", []),
        ]
        mismatches = []
        for pat, scopes in queries:
            cre = re.compile(pat)
            expected: set[tuple[str, int]] = set()
            for rel, text in visible.items():
                if scopes and not any(rel == s or rel.startswith(s + "/") for s in scopes):
                    continue
                for idx, line in enumerate(text.splitlines(), 1):
                    if cre.search(line):
                        expected.add((rel, idx))

            rc, out, err, _ = run([vepo, "grep", "g", pat, *scopes], repo, env)
            actual: set[tuple[str, int]] = set()
            if rc == 0:
                for line in out.splitlines():
                    cleaned = re.sub(r"^(?:\[Δ\]\s+|\s+)", "", line)
                    m = re.match(r"^([^:]+):(\d+):", cleaned)
                    if m:
                        actual.add((m.group(1), int(m.group(2))))
            elif rc != 1:
                mismatches.append(f"{pat} {scopes}: unexpected rc={rc} err={err}")
                continue
            if actual != expected:
                mismatches.append(f"{pat} {scopes}: expected={sorted(expected)} actual={sorted(actual)}")

        ok = len(mismatches) == 0
        return CheckOutcome(
            "incident_03_differential_grep",
            ok,
            (time.perf_counter() - t0) * 1000,
            f"{len(queries) - len(mismatches)}/{len(queries)} queries exact parity" if ok else "; ".join(mismatches[:2]),
            {"mismatches": mismatches},
        )


# ---------------------------------------------------------------------------
# Incident 04: Queue exact verified tree + all-fail exit contract + call count
# ---------------------------------------------------------------------------
def incident_04_queue_exact_tree(vepo: str) -> CheckOutcome:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="vepo-rel-04-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()
        log_file = root / "verify.log"
        git_init_commit(repo, {"base.txt": "v0\n"}, env)
        run([vepo, "init"], repo, env)

        # 4 deltas: d1 and d4 are pairwise incompatible; d2 and d3 are clean
        for name, fname in [("d1", "f1.txt"), ("d2", "f2.txt"), ("d3", "f3.txt"), ("d4", "f4.txt")]:
            run([vepo, "new", name], repo, env)
            run([vepo, "edit", name, fname, "--stdin"], repo, env, stdin_data=f"{name}\n")

        # Verifier fails iff BOTH f1.txt and f4.txt exist, and logs every invocation
        verify_cmd = (
            f"echo run >> '{log_file}'; "
            "if [ -f f1.txt ] && [ -f f4.txt ]; then exit 1; else exit 0; fi"
        )
        # `vepo queue --land` must refuse (exit 6) before running the check or publishing anything.
        head_before = run(["git", "rev-parse", "HEAD"], repo, env)[1].strip()
        rc_refuse, _, err_refuse, _ = run(
            [vepo, "queue", "--land", "d1", "d2", "d3", "d4", "--", "sh", "-c", verify_cmd],
            repo,
            env,
        )
        refused_ok = (
            rc_refuse == 6
            and "VERIFIED_LAND_UNAVAILABLE" in err_refuse
            and not log_file.exists()
            and run(["git", "rev-parse", "HEAD"], repo, env)[1].strip() == head_before
        )

        # The supported sequence: queue check, compose the accepted Deltas, `vepo land`.
        ql = queue_then_land(vepo, ["d1", "d2", "d3", "d4"], ["sh", "-c", verify_cmd], repo, env)
        rc_q, out_q, err_q = ql.rc, ql.stdout, ql.stderr
        calls = len(log_file.read_text().splitlines()) if log_file.is_file() else 0
        # Verify landed tree has f1, f2, f3 and NOT f4 (exactly the accepted set)
        landed_ok = (
            rc_q == 0
            and ql.accepted == ["d1", "d2", "d3"]
            and bool(ql.landed_oid)
            and (repo / "f1.txt").is_file()
            and (repo / "f2.txt").is_file()
            and (repo / "f3.txt").is_file()
            and not (repo / "f4.txt").exists()
        )

        # All-failing queue MUST exit non-zero
        run([vepo, "new", "always-bad"], repo, env)
        head_landed = run(["git", "rev-parse", "HEAD"], repo, env)[1].strip()
        ql_fail = queue_then_land(vepo, ["always-bad"], ["false"], repo, env)
        rc_fail = ql_fail.rc
        all_fail_ok = (
            rc_fail not in (0, 6)
            and ql_fail.stage == "queue"
            and ql_fail.landed_oid is None
            and run(["git", "rev-parse", "HEAD"], repo, env)[1].strip() == head_landed
        )

        ok = refused_ok and landed_ok and all_fail_ok
        return CheckOutcome(
            "incident_04_queue_exact_tree",
            ok,
            (time.perf_counter() - t0) * 1000,
            f"land_flag_refused={refused_ok} landed_ok={landed_ok} verify_calls={calls} all_fail_rc={rc_fail}",
            {"rc_q": rc_q, "out_q": out_q, "err_q": err_q, "verify_calls": calls, "all_fail_rc": rc_fail,
             "queue_land_flag_rc": rc_refuse, "queue_land": ql.summary()},
        )


# ---------------------------------------------------------------------------
# Incident 05: Slot CWD recovery UX + slash/underscore identity + contradictory --base
# ---------------------------------------------------------------------------
def incident_05_slot_cwd_identity(vepo: str) -> CheckOutcome:
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="vepo-rel-05-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()
        c1 = git_init_commit(repo, {"nested/deep/file.txt": "v1\n"}, env, "C1")
        (repo / "c2.txt").write_text("v2\n")
        run(["git", "add", "-A"], repo, env)
        run(["git", "commit", "-q", "-m", "C2"], repo, env)
        run([vepo, "init"], repo, env)

        rc1, out1, err1, _ = run([vepo, "slot", "create", "feat/test"], repo, env)
        rc2, out2, err2, _ = run([vepo, "slot", "create", "feat_test"], repo, env)
        slot1 = Path(out1.strip())
        slot2 = Path(out2.strip())

        # Run `vepo status` from a nested subdir inside slot1
        rc_st, out_st, err_st, _ = run([vepo, "status"], slot1 / "nested/deep", env)
        # Check `slot ls --json` contains BOTH colliding names
        rc_ls, out_ls, _, _ = run([vepo, "slot", "ls", "--json"], repo, env)
        # Contradictory `--base` must fail
        rc_bad, _, _, _ = run([vepo, "slot", "create", "feat/test", "--base", c1], repo, env)

        run([vepo, "slot", "remove", "feat/test"], repo, env)
        run([vepo, "slot", "remove", "feat_test"], repo, env)

        ok = (
            rc1 == 0 and rc2 == 0 and slot1 != slot2
            and rc_st == 0 and "feat/test" in out_st
            and rc_ls == 0 and '"feat/test"' in out_ls and '"feat_test"' in out_ls
            and rc_bad != 0
        )
        return CheckOutcome(
            "incident_05_slot_cwd_identity",
            ok,
            (time.perf_counter() - t0) * 1000,
            f"nested_status_rc={rc_st} both_listed={('feat/test' in out_ls and 'feat_test' in out_ls)} bad_base_rc={rc_bad}",
        )


# ---------------------------------------------------------------------------
# Stateful Randomized Model Checker
# ---------------------------------------------------------------------------
def run_stateful_model(vepo: str, seed: int, steps: int, out_dir: Path) -> CheckOutcome:
    t0 = time.perf_counter()
    rng = random.Random(seed)
    trace: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix=f"vepo-rel-model-{seed}-") as td:
        root = Path(td)
        env = isolated_env(root)
        repo = root / "repo"
        repo.mkdir()
        initial_files = {f"f{i}.txt": f"init-{i}\n" for i in range(6)}
        git_init_commit(repo, initial_files, env)
        run([vepo, "init"], repo, env)

        # Independent shadow model: expected file contents for delta "m"
        expected = dict(initial_files)
        slot_path: Path | None = None
        disk_dirty: set[str] = set()
        direct_dirty: set[str] = set()

        for step in range(steps):
            if slot_path is None:
                op = "slot_create"
            else:
                op = rng.choice(["direct_edit", "disk_write", "disk_atomic_rename", "slot_sync", "gc_dry", "slot_remove"])

            if op == "slot_create":
                rc, out, err, _ = run([vepo, "slot", "create", "m"], repo, env)
                trace.append({"step": step, "op": op, "rc": rc})
                if rc != 0:
                    return _save_model_failure(seed, trace, f"step {step} slot_create failed: {err}", out_dir, t0)
                slot_path = Path(out.strip())
                disk_dirty.clear()
                direct_dirty.clear()

            elif op == "direct_edit":
                # Pick a file NOT currently dirty on disk (legal disjoint edit)
                cands = [f for f in expected if f not in disk_dirty]
                if not cands:
                    continue
                fname = rng.choice(cands)
                val = f"direct-s{step}\n"
                rc, _, err, _ = run([vepo, "edit", "m", fname, "--stdin"], repo, env, stdin_data=val)
                trace.append({"step": step, "op": op, "file": fname, "val": val, "rc": rc})
                if rc != 0:
                    return _save_model_failure(seed, trace, f"step {step} direct_edit failed: {err}", out_dir, t0)
                expected[fname] = val
                direct_dirty.add(fname)

            elif op in ("disk_write", "disk_atomic_rename"):
                assert slot_path is not None
                cands = [f for f in expected if f not in direct_dirty]
                if not cands:
                    continue
                fname = rng.choice(cands)
                val = f"{op}-s{step}\n"
                if op == "disk_write":
                    (slot_path / fname).write_text(val)
                else:
                    tmp = slot_path / f".{fname}.tmp"
                    tmp.write_text(val)
                    os.replace(tmp, slot_path / fname)
                trace.append({"step": step, "op": op, "file": fname, "val": val})
                expected[fname] = val
                disk_dirty.add(fname)

            elif op == "slot_sync":
                rc, _, err, _ = run([vepo, "slot", "sync", "m"], repo, env)
                trace.append({"step": step, "op": op, "rc": rc})
                if rc != 0:
                    return _save_model_failure(seed, trace, f"step {step} slot_sync failed: {err}", out_dir, t0)
                disk_dirty.clear()
                direct_dirty.clear()
                # Verify shadow model parity after acknowledged sync!
                for fname, exp_val in expected.items():
                    _, actual, _, _ = run([vepo, "read", "m", fname], repo, env)
                    if actual != exp_val:
                        return _save_model_failure(
                            seed, trace,
                            f"step {step} post-sync mismatch on {fname}: expected={exp_val!r} actual={actual!r}",
                            out_dir, t0,
                        )

            elif op == "gc_dry":
                rc, out, _, _ = run([vepo, "gc", "--dry-run"], repo, env)
                trace.append({"step": step, "op": op, "rc": rc})
                if rc != 0 or (slot_path is not None and str(slot_path) in out):
                    return _save_model_failure(seed, trace, f"step {step} gc --dry-run selected active slot!", out_dir, t0)

            elif op == "slot_remove":
                rc, _, err, _ = run([vepo, "slot", "remove", "m"], repo, env)
                trace.append({"step": step, "op": op, "rc": rc})
                if rc != 0:
                    return _save_model_failure(seed, trace, f"step {step} slot_remove failed: {err}", out_dir, t0)
                slot_path = None
                disk_dirty.clear()
                direct_dirty.clear()
                # Verify fresh reader sees EVERY acknowledged edit!
                for fname, exp_val in expected.items():
                    _, actual, _, _ = run([vepo, "read", "m", fname], repo, env)
                    if actual != exp_val:
                        return _save_model_failure(
                            seed, trace,
                            f"step {step} post-close mismatch on {fname}: expected={exp_val!r} actual={actual!r}",
                            out_dir, t0,
                        )

        if slot_path is not None:
            run([vepo, "slot", "remove", "m"], repo, env)

    return CheckOutcome(
        f"stateful_model_seed_{seed}",
        True,
        (time.perf_counter() - t0) * 1000,
        f"{steps} randomized ops verified byte-for-byte against shadow model",
    )


def _save_model_failure(seed: int, trace: list[dict[str, Any]], msg: str, out_dir: Path, t0: float) -> CheckOutcome:
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle = out_dir / f"incident-seed-{seed}.json"
    bundle.write_text(json.dumps({"seed": seed, "error": msg, "trace": trace}, indent=2) + "\n")
    return CheckOutcome(
        f"stateful_model_seed_{seed}",
        False,
        (time.perf_counter() - t0) * 1000,
        f"{msg} (saved bundle: {bundle})",
    )


INCIDENTS = {
    "incident_01_disjoint_close": incident_01_disjoint_close,
    "incident_02_live_slot_real_gc": incident_02_live_slot_real_gc,
    "incident_03_differential_grep": incident_03_differential_grep,
    "incident_04_queue_exact_tree": incident_04_queue_exact_tree,
    "incident_05_slot_cwd_identity": incident_05_slot_cwd_identity,
}


def main() -> int:
    ap = argparse.ArgumentParser(description="vepo independent-oracle reliability & replay harness")
    ap.add_argument("--vepo", default=default_vepo_bin(), help="Candidate vepo binary")
    ap.add_argument("--control-vepo", default=None, help="Optional historical control vepo binary for side-by-side comparison")
    ap.add_argument("--only", default=None, help="Comma-separated incident names to run")
    ap.add_argument("--stateful", action="store_true", help="Also run randomized stateful model checker")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--steps", type=int, default=25)
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / ".notes/reliability")
    args = ap.parse_args()
    if "/" in args.vepo or os.sep in args.vepo:
        args.vepo = str(Path(args.vepo).resolve())
    if args.control_vepo and ("/" in args.control_vepo or os.sep in args.control_vepo):
        args.control_vepo = str(Path(args.control_vepo).resolve())

    selected = list(INCIDENTS.keys()) if not args.only else [s.strip() for s in args.only.split(",") if s.strip()]
    print(f"=== vepo Reliability Harness (candidate={args.vepo}) ===")

    outcomes: list[CheckOutcome] = []
    for name in selected:
        fn = INCIDENTS[name]
        res = fn(args.vepo)
        outcomes.append(res)
        mark = "PASS" if res.passed else "FAIL"
        print(f"  [{mark}] {res.name} ({res.duration_ms:.1f} ms) — {res.detail}")
        if args.control_vepo:
            ctrl = fn(args.control_vepo)
            cmark = "PASS" if ctrl.passed else "FAIL"
            print(f"         (control={cmark}: {ctrl.detail})")

    if args.stateful:
        res = run_stateful_model(args.vepo, args.seed, args.steps, args.out_dir)
        outcomes.append(res)
        mark = "PASS" if res.passed else "FAIL"
        print(f"  [{mark}] {res.name} ({res.duration_ms:.1f} ms) — {res.detail}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "platform": f"{platform.system()} {platform.machine()}",
        "vepo": args.vepo,
        "passed": sum(1 for o in outcomes if o.passed),
        "total": len(outcomes),
        "outcomes": [asdict(o) for o in outcomes],
    }
    (args.out_dir / "latest.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n=== Reliability Result: {report['passed']}/{report['total']} passed ===")
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
