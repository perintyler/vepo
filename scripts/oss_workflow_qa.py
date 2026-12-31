#!/usr/bin/env python3
"""Real open-source repository developer/agent workflow simulator & benchmark suite for vepo.

Clones and caches real OSS repositories under `/tmp/vepo-oss-qa-cache` (never mutating
anything outside `/tmp`), copies a fresh working tree per run, and executes a 7-step
end-to-end developer & multi-agent simulation for each repo:

  Step A: Dirty host checkout (modified tracked, staged, untracked) + full SHA-256 snapshot
  Step B: `vepo init`, cold slot, 4x parallel warm slots, physical APFS disk delta, clean git status
  Step C: Zero-env `rg` shim (`.vepo-slot-meta` auto-discovery) hit rate & latency vs real `rg`
  Step D: Zero-knowledge `vepo mcp` (`cwd=slot`, no `VEPO_DELTA`, no `delta` arg) + live shell edit
  Step E: Parallel semantic lifting & `vepo compose --fail-on-conflict` (source file + `pnpm-lock.yaml`)
  Step F: Live `vepo mount --daemon` -> `--switch` -> `vepo unmount` + `vepo doctor --json`
  Step G: Zero host mutation verification against Step A snapshot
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
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)


DEFAULT_VEPO_BIN = os.environ.get("VEPO_BIN") or str(Path(__file__).resolve().parent.parent / "target" / "release" / "vepo")
DEFAULT_CACHE_DIR = "/tmp/vepo-oss-qa-cache"


@dataclass(frozen=True)
class RepoSpec:
    slug: str  # e.g. "BurntSushi/ripgrep"
    short_name: str  # e.g. "ripgrep"
    language: str
    preferred_exts: tuple[str, ...]
    rg_queries: tuple[str, str, str]
    mcp_grep_query: str
    mcp_file_query: str


REPO_SPECS: list[RepoSpec] = [
    RepoSpec(
        slug="BurntSushi/ripgrep",
        short_name="ripgrep",
        language="Rust",
        preferred_exts=(".rs",),
        rg_queries=("HiArgs", "SearchWorker", "Printer"),
        mcp_grep_query="SearchWorker",
        mcp_file_query="search",
    ),
    RepoSpec(
        slug="colinhacks/zod",
        short_name="zod",
        language="TypeScript",
        preferred_exts=(".ts",),
        rg_queries=("ZodError", "safeParse", "ZodType"),
        mcp_grep_query="safeParse",
        mcp_file_query="types",
    ),
    RepoSpec(
        slug="fastapi/fastapi",
        short_name="fastapi",
        language="Python",
        preferred_exts=(".py",),
        rg_queries=("FastAPI", "APIRouter", "Depends"),
        mcp_grep_query="APIRouter",
        mcp_file_query="routing",
    ),
    RepoSpec(
        slug="vuejs/core",
        short_name="vue-core",
        language="Vue+TS",
        preferred_exts=(".vue", ".ts"),
        rg_queries=("createApp", "reactive", "computed"),
        mcp_grep_query="createApp",
        mcp_file_query="reactive",
    ),
]


@dataclass
class StepResult:
    name: str
    passed: bool
    duration_ms: float
    details: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


def now_ms() -> float:
    return time.perf_counter() * 1000.0


def run_cmd(
    cmd: list[str],
    cwd: Path | str,
    env: dict[str, str] | None = None,
    stdin_data: str | None = None,
    timeout: float = 120.0,
) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env,
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        ms = (time.perf_counter() - t0) * 1000.0
        return proc.returncode, proc.stdout, proc.stderr, ms
    except subprocess.TimeoutExpired as exc:
        ms = (time.perf_counter() - t0) * 1000.0
        out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return 124, out, f"TIMEOUT after {timeout}s\n{err}", ms


def du_sk_kb(path: Path) -> int:
    if not path.exists():
        return 0
    rc, out, _, _ = run_cmd(["du", "-sk", str(path)], cwd=path.parent)
    if rc != 0 or not out.strip():
        return 0
    try:
        return int(out.strip().split()[0])
    except (ValueError, IndexError):
        return 0


def find_real_rg(vepo_bin: Path) -> str | None:
    vepo_real = os.path.realpath(str(vepo_bin))
    candidates: list[str] = []
    for p in os.environ.get("PATH", "").split(os.pathsep):
        if p:
            candidates.append(os.path.join(p, "rg"))
    candidates.extend(["/opt/homebrew/bin/rg", "/usr/local/bin/rg", "/usr/bin/rg"])
    seen: set[str] = set()
    for cand in candidates:
        if cand in seen or not os.path.isfile(cand) or not os.access(cand, os.X_OK):
            continue
        seen.add(cand)
        resolved = os.path.realpath(cand)
        if resolved == vepo_real or os.path.basename(resolved) == "vepo":
            continue
        return cand
    return None


def clean_vepo_env(base_env: dict[str, str], skeleton_dir: Path) -> dict[str, str]:
    env = dict(base_env)
    for key in (
        "VEPO_LEASE_SOCK",
        "VEPO_SLOT_DIR",
        "VEPO_SLOT",
        "VEPO_DELTA",
        "VEPO_RG_SHIM_LOG",
        "VEPO_REAL_RG",
    ):
        env.pop(key, None)
    env["VEPO_SKELETON_DIR"] = str(skeleton_dir)
    return env


def snapshot_host_hashes(repo_dir: Path) -> dict[str, str]:
    """Hash all regular files and symlink targets in repo_dir, excluding .git/ and .vepo/."""
    hashes: dict[str, str] = {}
    for root, dirs, files in os.walk(repo_dir, topdown=True, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in (".git", ".vepo"))
        for fname in sorted(files):
            fpath = Path(root) / fname
            rel = str(fpath.relative_to(repo_dir))
            if fpath.is_symlink():
                hashes[rel] = f"symlink:{os.readlink(fpath)}"
            elif fpath.is_file():
                h = hashlib.sha256()
                with fpath.open("rb") as fh:
                    while True:
                        chunk = fh.read(65536)
                        if not chunk:
                            break
                        h.update(chunk)
                hashes[rel] = h.hexdigest()
    return hashes


def diff_snapshots(before: dict[str, str], after: dict[str, str]) -> dict[str, list[str]]:
    before_keys = set(before.keys())
    after_keys = set(after.keys())
    added = sorted(after_keys - before_keys)
    removed = sorted(before_keys - after_keys)
    modified = sorted(k for k in (before_keys & after_keys) if before[k] != after[k])
    return {"added": added, "removed": removed, "modified": modified}


def ensure_cached_repo(spec: RepoSpec, cache_dir: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    target = cache_dir / spec.short_name
    if (target / ".git").is_dir():
        return target
    if target.exists():
        shutil.rmtree(target)
    url = f"https://github.com/{spec.slug}.git"
    print(f"  [clone] git clone --depth 1 {url} -> {target}", flush=True)
    rc, out, err, ms = run_cmd(
        ["git", "clone", "--depth", "1", url, str(target)],
        cwd=cache_dir,
        timeout=300.0,
    )
    if rc != 0:
        raise RuntimeError(f"git clone failed for {spec.slug} (rc={rc}): {err or out}")
    print(f"  [clone] {spec.slug} cloned in {ms:.0f} ms", flush=True)
    return target


def copy_fresh_working_tree(cached_repo: Path, dst: Path) -> None:
    rc, out, err, _ = run_cmd(["cp", "-R", str(cached_repo), str(dst)], cwd=dst.parent, timeout=120.0)
    if rc != 0:
        raise RuntimeError(f"cp -R failed: {err or out}")
    # Ensure git user config exists locally for any git operations
    run_cmd(["git", "config", "user.name", "vepo-qa"], cwd=dst)
    run_cmd(["git", "config", "user.email", "vepo-qa@example.com"], cwd=dst)


def git_tracked_files(repo_dir: Path) -> list[str]:
    rc, out, _, _ = run_cmd(["git", "ls-files"], cwd=repo_dir)
    if rc != 0:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def pick_source_file(repo_dir: Path, preferred_exts: tuple[str, ...], min_lines: int = 30) -> str:
    tracked = git_tracked_files(repo_dir)
    for ext in preferred_exts:
        candidates: list[tuple[int, str]] = []
        for rel in tracked:
            if not rel.endswith(ext):
                continue
            # Prefer non-test, non-fixture, non-minified source files
            low = rel.lower()
            if any(skip in low for skip in ("test", "spec", "fixture", "bench", "example", ".d.ts", "dist/")):
                continue
            p = repo_dir / rel
            if not p.is_file() or p.is_symlink():
                continue
            try:
                text = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            lines = text.splitlines()
            if min_lines <= len(lines) <= 600:
                candidates.append((len(lines), rel))
        if candidates:
            # Pick a medium-sized file near the median
            candidates.sort()
            return candidates[len(candidates) // 2][1]
    # Fallback: any file with preferred_exts regardless of test/size
    for ext in preferred_exts:
        for rel in tracked:
            if rel.endswith(ext):
                p = repo_dir / rel
                if p.is_file() and not p.is_symlink():
                    try:
                        lines = p.read_text(encoding="utf-8").splitlines()
                        if len(lines) >= 10:
                            return rel
                    except UnicodeDecodeError:
                        continue
    raise RuntimeError(f"Could not find suitable source file with extensions {preferred_exts} in {repo_dir}")


def pick_dirty_host_files(repo_dir: Path, exclude: set[str]) -> tuple[str, str]:
    """Pick two tracked text files to dirty (one unstaged, one staged)."""
    tracked = git_tracked_files(repo_dir)
    chosen: list[str] = []
    for preferred in ("README.md", "LICENSE", "Cargo.toml", "package.json", "pyproject.toml"):
        if preferred in tracked and preferred not in exclude and (repo_dir / preferred).is_file():
            chosen.append(preferred)
            if len(chosen) == 2:
                return chosen[0], chosen[1]
    for rel in tracked:
        if rel in exclude or rel in chosen:
            continue
        p = repo_dir / rel
        if p.is_file() and not p.is_symlink() and rel.endswith((".md", ".txt", ".toml", ".json", ".rs", ".ts", ".py")):
            chosen.append(rel)
            if len(chosen) == 2:
                return chosen[0], chosen[1]
    raise RuntimeError("Not enough tracked files to dirty host")


def comment_line_for_file(rel_path: str, tag: str) -> str:
    if rel_path.endswith(".py"):
        return f"# {tag}"
    if rel_path.endswith(".vue"):
        return f"<!-- {tag} -->"
    return f"// {tag}"


def make_disjoint_source_edits(content: str, rel_path: str) -> tuple[str, str, str, str]:
    """Return (content_a, content_b, marker_a, marker_b) with disjoint edits in a source file."""
    lines = content.splitlines(keepends=True)
    if not lines:
        lines = ["\n"]
    marker_a = f"VEPO_QA_COMPOSE_EDIT_ALPHA_{Path(rel_path).stem}"
    marker_b = f"VEPO_QA_COMPOSE_EDIT_BETA_{Path(rel_path).stem}"
    comment_a = comment_line_for_file(rel_path, marker_a) + "\n"
    comment_b = comment_line_for_file(rel_path, marker_b) + "\n"

    # For .vue files, place comments inside <template> or at top/bottom safely;
    # for .rs/.ts/.py, place near line 0 (after shebang/doc header if any) and at EOF.
    insert_top = 0
    if lines and lines[0].startswith("#!"):
        insert_top = 1
    lines_a = list(lines)
    lines_a.insert(insert_top, comment_a)

    lines_b = list(lines)
    if lines_b and not lines_b[-1].endswith("\n"):
        lines_b[-1] = lines_b[-1] + "\n"
    lines_b.append(comment_b)

    return "".join(lines_a), "".join(lines_b), marker_a, marker_b


def make_disjoint_pnpm_lock_edits(content: str) -> tuple[str, str, str, str] | None:
    """Create two disjoint package additions in a real pnpm-lock.yaml file."""
    lines = content.splitlines(keepends=True)
    pkg_section_idx = None
    for i, line in enumerate(lines):
        if line.rstrip("\r\n") == "packages:":
            pkg_section_idx = i
            break
    if pkg_section_idx is None:
        return None

    # Find end of `packages:` section (next top-level non-indented key or EOF)
    pkg_end_idx = len(lines)
    for i in range(pkg_section_idx + 1, len(lines)):
        raw = lines[i]
        if raw.strip() and not raw.startswith((" ", "\t", "#")):
            pkg_end_idx = i
            break

    # Detect pnpm lockfile version to match key style (v9 uses `pkg@1.0.0:`, v6 uses `/pkg@1.0.0:`)
    sample_key = ""
    for i in range(pkg_section_idx + 1, min(pkg_section_idx + 20, pkg_end_idx)):
        m = re.match(r"^  ([^\s:][^:]*):\s*$", lines[i])
        if m:
            sample_key = m.group(1)
            break

    if sample_key.startswith("/") or sample_key.startswith("'/"):
        pkg_a_key = "/vepo-qa-alpha@1.0.0"
        pkg_b_key = "/vepo-qa-zeta@1.0.0"
    else:
        pkg_a_key = "vepo-qa-alpha@1.0.0"
        pkg_b_key = "vepo-qa-zeta@1.0.0"

    entry_a = (
        f"  {pkg_a_key}:\n"
        f"    resolution: {{integrity: sha512-vepoQaAlphaIntegrity000000000000000000000000000000000000000000000000000000000000000000==}}\n\n"
    )
    entry_b = (
        f"\n  {pkg_b_key}:\n"
        f"    resolution: {{integrity: sha512-vepoQaZetaIntegrity0000000000000000000000000000000000000000000000000000000000000000000==}}\n"
    )

    # Insert entry_a right after `packages:` and entry_b at the end of `packages:`
    lines_a = list(lines)
    lines_a.insert(pkg_section_idx + 1, entry_a)

    lines_b = list(lines)
    lines_b.insert(pkg_end_idx, entry_b)

    return "".join(lines_a), "".join(lines_b), pkg_a_key, pkg_b_key


def parse_rg_shim_log(log_path: Path) -> tuple[int, int, list[dict[str, Any]]]:
    if not log_path.is_file():
        return 0, 0, []
    fast_hits = 0
    fallbacks = 0
    records: list[dict[str, Any]] = []
    for raw in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(rec, dict):
            continue
        records.append(rec)
        mode = rec.get("mode")
        if mode == "fast_path":
            fast_hits += 1
        elif mode == "fallback":
            fallbacks += 1
    return fast_hits, fallbacks, records


def mcp_call(
    proc: subprocess.Popen[str],
    req_id: int,
    tool_name: str,
    arguments: dict[str, Any],
) -> tuple[dict[str, Any], str, float]:
    assert proc.stdin is not None and proc.stdout is not None
    payload = {
        "jsonrpc": "2.0",
        "id": req_id,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    t0 = time.perf_counter()
    proc.stdin.write(json.dumps(payload) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    ms = (time.perf_counter() - t0) * 1000.0
    if not line:
        raise RuntimeError(f"vepo mcp EOF while waiting for {tool_name} (id={req_id})")
    resp = json.loads(line)
    text_parts: list[str] = []
    result = resp.get("result")
    if isinstance(result, dict):
        for item in result.get("content", []):
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(str(item.get("text", "")))
    return resp, "\n".join(text_parts), ms


def run_repo_suite(
    spec: RepoSpec,
    vepo_bin: Path,
    cache_dir: Path,
    real_rg: str | None,
    keep_temp: bool = False,
) -> dict[str, Any]:
    print(f"\n=== [{spec.slug}] ({spec.language}) ===", flush=True)
    cached_repo = ensure_cached_repo(spec, cache_dir)

    run_root = Path(tempfile.mkdtemp(prefix=f"vepo-oss-qa-{spec.short_name}-"))
    repo_dir = run_root / "repo"
    skeleton_dir = run_root / "skeletons"
    skeleton_dir.mkdir(parents=True, exist_ok=True)
    shim_bin_dir = run_root / "shim-bin"
    shim_bin_dir.mkdir(parents=True, exist_ok=True)

    result: dict[str, Any] = {
        "repo": spec.slug,
        "short_name": spec.short_name,
        "language": spec.language,
        "steps": {},
        "passed": True,
        "bugs": [],
    }
    created_slots: list[str] = []
    mount_active = False
    base_env = clean_vepo_env(os.environ.copy(), skeleton_dir)

    try:
        copy_fresh_working_tree(cached_repo, repo_dir)
        repo_disk_kb = du_sk_kb(repo_dir)
        tracked_count = len(git_tracked_files(repo_dir))
        source_file = pick_source_file(repo_dir, spec.preferred_exts)
        dirty_unstaged, dirty_staged = pick_dirty_host_files(repo_dir, exclude={source_file})
        result["repo_disk_kb"] = repo_disk_kb
        result["tracked_files"] = tracked_count
        result["selected_source_file"] = source_file
        print(
            f"  repo_disk={repo_disk_kb} KB, tracked_files={tracked_count}, source_file={source_file}",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step A: Dirty host + full SHA-256 snapshot
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_a_errors: list[str] = []
        with (repo_dir / dirty_unstaged).open("a", encoding="utf-8") as fh:
            fh.write("\n# VEPO_QA_HOST_DIRTY_UNSTAGED\n")
        with (repo_dir / dirty_staged).open("a", encoding="utf-8") as fh:
            fh.write("\n# VEPO_QA_HOST_DIRTY_STAGED\n")
        rc_add, _, err_add, _ = run_cmd(["git", "add", dirty_staged], cwd=repo_dir)
        if rc_add != 0:
            step_a_errors.append(f"git add failed: {err_add}")
        untracked_file = repo_dir / "VEPO_QA_HOST_UNTRACKED.txt"
        untracked_file.write_text("untracked host sentinel\n", encoding="utf-8")

        rc_st, out_st, err_st, _ = run_cmd(["git", "status", "--porcelain"], cwd=repo_dir)
        if rc_st != 0 or not out_st.strip():
            step_a_errors.append(f"Expected dirty host git status, got rc={rc_st} out={out_st!r} err={err_st!r}")

        host_snapshot_before = snapshot_host_hashes(repo_dir)
        step_a = StepResult(
            name="A_dirty_host",
            passed=len(step_a_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={
                "dirty_unstaged": dirty_unstaged,
                "dirty_staged": dirty_staged,
                "untracked": untracked_file.name,
                "host_status_lines": len(out_st.splitlines()),
                "hashed_files": len(host_snapshot_before),
            },
            errors=step_a_errors,
        )
        result["steps"]["A"] = step_a.__dict__
        print(f"  [Step A] {'PASS' if step_a.passed else 'FAIL'} ({step_a.duration_ms} ms, {len(host_snapshot_before)} files hashed)", flush=True)

        # ------------------------------------------------------------------
        # Step B: vepo init + cold slot + 4x parallel warm slots + APFS disk delta
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_b_errors: list[str] = []
        rc_init, out_init, err_init, init_ms = run_cmd([str(vepo_bin), "init"], cwd=repo_dir, env=base_env)
        if rc_init != 0:
            step_b_errors.append(f"vepo init failed (rc={rc_init}): {err_init or out_init}")

        skel_kb_before = du_sk_kb(skeleton_dir)
        rc_cold, out_cold, err_cold, cold_slot_ms = run_cmd(
            [str(vepo_bin), "slot", "create", "slot-cold"],
            cwd=repo_dir,
            env=base_env,
        )
        slot_cold_path = Path(out_cold.strip().splitlines()[-1].strip()) if out_cold.strip() else Path()
        if rc_cold != 0 or not slot_cold_path.is_dir():
            step_b_errors.append(f"cold slot create failed (rc={rc_cold}): out={out_cold!r} err={err_cold!r}")
        else:
            created_slots.append("slot-cold")

        skel_kb_after_cold = du_sk_kb(skeleton_dir)

        # Assert git status --porcelain is clean inside cold slot despite dirty host
        cold_git_clean = False
        cold_git_out = ""
        if slot_cold_path.is_dir():
            rc_gs, cold_git_out, err_gs, _ = run_cmd(["git", "status", "--porcelain"], cwd=slot_cold_path)
            cold_git_clean = rc_gs == 0 and cold_git_out.strip() == ""
            if not cold_git_clean:
                step_b_errors.append(
                    f"slot-cold git status NOT clean (rc={rc_gs}): {cold_git_out.strip()[:300]} {err_gs.strip()[:200]}"
                )

        # Spawn 4 parallel warm slots
        warm_names = ["slot-w1", "slot-w2", "slot-w3", "slot-w4"]

        def _create_warm(name: str) -> tuple[str, int, str, str, float]:
            rc, out, err, ms = run_cmd([str(vepo_bin), "slot", "create", name], cwd=repo_dir, env=base_env)
            return name, rc, out, err, ms

        t_wave = time.perf_counter()
        warm_results: list[tuple[str, int, str, str, float]] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futs = [pool.submit(_create_warm, n) for n in warm_names]
            for fut in concurrent.futures.as_completed(futs):
                warm_results.append(fut.result())
        wave_4x_ms = (time.perf_counter() - t_wave) * 1000.0
        skel_kb_after_4x = du_sk_kb(skeleton_dir)

        warm_slot_ms_list: list[float] = []
        warm_clean_count = 0
        for name, rc, out, err, ms in sorted(warm_results, key=lambda x: x[0]):
            warm_slot_ms_list.append(round(ms, 1))
            spath = Path(out.strip().splitlines()[-1].strip()) if out.strip() else Path()
            if rc != 0 or not spath.is_dir():
                step_b_errors.append(f"warm slot {name} failed (rc={rc}): out={out!r} err={err!r}")
                continue
            created_slots.append(name)
            rc_wgs, out_wgs, err_wgs, _ = run_cmd(["git", "status", "--porcelain"], cwd=spath)
            if rc_wgs == 0 and out_wgs.strip() == "":
                warm_clean_count += 1
            else:
                step_b_errors.append(
                    f"warm slot {name} git status NOT clean (rc={rc_wgs}): {out_wgs.strip()[:200]} {err_wgs.strip()[:200]}"
                )

        apfs_delta_4x_kb = skel_kb_after_4x - skel_kb_after_cold
        step_b = StepResult(
            name="B_slots_and_apfs",
            passed=len(step_b_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={
                "init_ms": round(init_ms, 1),
                "cold_slot_ms": round(cold_slot_ms, 1),
                "wave_4x_ms": round(wave_4x_ms, 1),
                "warm_slot_ms": warm_slot_ms_list,
                "skel_kb_before": skel_kb_before,
                "skel_kb_after_cold": skel_kb_after_cold,
                "skel_kb_after_4x": skel_kb_after_4x,
                "apfs_delta_4x_kb": apfs_delta_4x_kb,
                "apfs_delta_per_warm_slot_kb": round(apfs_delta_4x_kb / 4.0, 1),
                "cold_git_clean": cold_git_clean,
                "warm_git_clean_count": warm_clean_count,
            },
            errors=step_b_errors,
        )
        result["steps"]["B"] = step_b.__dict__
        print(
            f"  [Step B] {'PASS' if step_b.passed else 'FAIL'} "
            f"(init={init_ms:.0f}ms, cold={cold_slot_ms:.0f}ms, 4x_wave={wave_4x_ms:.0f}ms, "
            f"apfs_4x_delta={apfs_delta_4x_kb}KB, clean={cold_git_clean}/{warm_clean_count}/4)",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step C: Zero-env `rg` shim & hit rate vs real `rg`
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_c_errors: list[str] = []
        shim_rg = shim_bin_dir / "rg"
        if shim_rg.exists() or shim_rg.is_symlink():
            shim_rg.unlink()
        os.symlink(str(vepo_bin), str(shim_rg))
        rg_log_path = run_root / "rg-shim.jsonl"

        # Strictly strip VEPO_LEASE_SOCK and VEPO_SLOT_DIR (and VEPO_DELTA) to test .vepo-slot-meta
        rg_env = clean_vepo_env(os.environ.copy(), skeleton_dir)
        rg_env["VEPO_RG_SHIM_LOG"] = str(rg_log_path)
        if real_rg:
            rg_env["VEPO_REAL_RG"] = real_rg

        shim_latencies: list[float] = []
        real_latencies: list[float] = []
        query_reports: list[dict[str, Any]] = []

        if not slot_cold_path.is_dir():
            step_c_errors.append("Skipping Step C: slot-cold does not exist")
        else:
            for q in spec.rg_queries:
                rc_s, out_s, err_s, ms_s = run_cmd(
                    [str(shim_rg), "-n", "--no-heading", q],
                    cwd=slot_cold_path,
                    env=rg_env,
                )
                shim_latencies.append(round(ms_s, 1))
                shim_lines = len(out_s.splitlines())

                real_ms = None
                real_lines = None
                rc_r = None
                if real_rg:
                    rc_r, out_r, err_r, ms_r = run_cmd(
                        [real_rg, "-n", "--no-heading", q],
                        cwd=slot_cold_path,
                        env=base_env,
                    )
                    real_ms = round(ms_r, 1)
                    real_latencies.append(real_ms)
                    real_lines = len(out_r.splitlines())
                    if rc_s != rc_r:
                        step_c_errors.append(
                            f"rg shim rc mismatch for {q!r}: shim={rc_s} real={rc_r} shim_err={err_s.strip()[:200]}"
                        )
                elif rc_s not in (0, 1):
                    step_c_errors.append(f"rg shim error for {q!r}: rc={rc_s} err={err_s.strip()[:200]}")

                query_reports.append(
                    {
                        "query": q,
                        "shim_rc": rc_s,
                        "shim_ms": round(ms_s, 1),
                        "shim_matches": shim_lines,
                        "real_rc": rc_r,
                        "real_ms": real_ms,
                        "real_matches": real_lines,
                    }
                )

        fast_hits, fallbacks, rg_records = parse_rg_shim_log(rg_log_path)
        total_rg_logged = fast_hits + fallbacks
        hit_rate = (fast_hits / total_rg_logged) if total_rg_logged > 0 else 0.0
        fallback_reasons = [r.get("reason") for r in rg_records if r.get("mode") == "fallback"]
        if total_rg_logged < len(spec.rg_queries):
            step_c_errors.append(
                f"Expected {len(spec.rg_queries)} VEPO_RG_SHIM_LOG entries, got {total_rg_logged}"
            )
        if fast_hits == 0:
            step_c_errors.append(
                f"rg shim fast-path hit rate was 0% (fallbacks={fallbacks}, reasons={fallback_reasons})"
            )

        step_c = StepResult(
            name="C_rg_shim_zero_env",
            passed=len(step_c_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={
                "real_rg": real_rg,
                "fast_hits": fast_hits,
                "fallbacks": fallbacks,
                "hit_rate": round(hit_rate, 3),
                "fallback_reasons": fallback_reasons,
                "shim_median_ms": round(statistics.median(shim_latencies), 1) if shim_latencies else None,
                "real_median_ms": round(statistics.median(real_latencies), 1) if real_latencies else None,
                "queries": query_reports,
            },
            errors=step_c_errors,
        )
        result["steps"]["C"] = step_c.__dict__
        print(
            f"  [Step C] {'PASS' if step_c.passed else 'FAIL'} "
            f"(hit_rate={fast_hits}/{total_rg_logged}={hit_rate*100:.0f}%, "
            f"shim_med={step_c.details['shim_median_ms']}ms vs real_med={step_c.details['real_median_ms']}ms)",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step D: Zero-knowledge `vepo mcp` + live shell edit
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_d_errors: list[str] = []
        mcp_timings: dict[str, Any] = {}
        if not slot_cold_path.is_dir():
            step_d_errors.append("Skipping Step D: slot-cold does not exist")
        else:
            mcp_env = clean_vepo_env(os.environ.copy(), skeleton_dir)
            proc = subprocess.Popen(
                [str(vepo_bin), "mcp"],
                cwd=str(slot_cold_path),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=mcp_env,
            )
            try:
                assert proc.stdin is not None and proc.stdout is not None
                proc.stdin.write(
                    json.dumps(
                        {
                            "jsonrpc": "2.0",
                            "id": 1,
                            "method": "initialize",
                            "params": {
                                "protocolVersion": "2024-11-05",
                                "capabilities": {},
                                "clientInfo": {"name": "oss-qa", "version": "1.0"},
                            },
                        }
                    )
                    + "\n"
                )
                proc.stdin.flush()
                init_resp = proc.stdout.readline()
                if not init_resp:
                    step_d_errors.append("vepo mcp EOF on initialize")
                else:
                    # 1. vepo_grep with NO delta arg
                    resp_g, text_g, ms_g = mcp_call(proc, 2, "vepo_grep", {"pattern": spec.mcp_grep_query})
                    mcp_timings["vepo_grep_ms"] = round(ms_g, 1)
                    if "error" in resp_g or not text_g.strip() or "No matches" in text_g:
                        step_d_errors.append(
                            f"vepo_grep({spec.mcp_grep_query!r}) failed/empty: {text_g[:250]} resp_err={resp_g.get('error')}"
                        )

                    # 2. vepo_find_files with NO delta arg
                    resp_f, text_f, ms_f = mcp_call(proc, 3, "vepo_find_files", {"query": spec.mcp_file_query})
                    mcp_timings["vepo_find_files_ms"] = round(ms_f, 1)
                    if "error" in resp_f or not text_f.strip() or "No files" in text_f:
                        step_d_errors.append(
                            f"vepo_find_files({spec.mcp_file_query!r}) failed/empty: {text_f[:250]} resp_err={resp_f.get('error')}"
                        )

                    # 3. vepo_read with NO delta arg
                    resp_r, text_r, ms_r = mcp_call(proc, 4, "vepo_read", {"path": source_file, "start_line": 1, "end_line": 30})
                    mcp_timings["vepo_read_ms"] = round(ms_r, 1)
                    if "error" in resp_r or not text_r.strip():
                        step_d_errors.append(
                            f"vepo_read({source_file!r}) failed/empty: {text_r[:250]} resp_err={resp_r.get('error')}"
                        )

                    # 4. Raw file write inside slot_cold, then verify immediate vepo_grep visibility
                    live_sentinel = f"VEPO_QA_LIVE_SHELL_EDIT_{spec.short_name.upper().replace('-', '_')}"
                    slot_source = slot_cold_path / source_file
                    with slot_source.open("a", encoding="utf-8") as fh:
                        fh.write("\n" + comment_line_for_file(source_file, live_sentinel) + "\n")

                    # Poll up to 2.0s (first check at 250ms, matching FSEvents debounce)
                    found_live = False
                    live_detect_ms = None
                    live_last_text = ""
                    t_live = time.perf_counter()
                    req_id = 5
                    for sleep_s in (0.25, 0.25, 0.5, 0.5, 0.5):
                        time.sleep(sleep_s)
                        resp_l, text_l, ms_l = mcp_call(proc, req_id, "vepo_grep", {"pattern": live_sentinel})
                        req_id += 1
                        live_last_text = text_l
                        if "error" not in resp_l and live_sentinel in text_l or source_file in text_l:
                            found_live = True
                            live_detect_ms = round((time.perf_counter() - t_live) * 1000.0, 1)
                            mcp_timings["vepo_grep_live_ms"] = round(ms_l, 1)
                            mcp_timings["live_detect_total_ms"] = live_detect_ms
                            break
                    if not found_live:
                        step_d_errors.append(
                            f"live vepo_grep did not find {live_sentinel!r} in {source_file} within 2.0s; last={live_last_text[:250]}"
                        )
            except Exception as exc:
                step_d_errors.append(f"vepo mcp exception: {exc}")
            finally:
                try:
                    if proc.stdin:
                        proc.stdin.close()
                    proc.wait(timeout=5)
                except Exception:
                    proc.kill()

        step_d = StepResult(
            name="D_mcp_zero_knowledge",
            passed=len(step_d_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details=mcp_timings,
            errors=step_d_errors,
        )
        result["steps"]["D"] = step_d.__dict__
        print(
            f"  [Step D] {'PASS' if step_d.passed else 'FAIL'} "
            f"(grep={mcp_timings.get('vepo_grep_ms')}ms, find={mcp_timings.get('vepo_find_files_ms')}ms, "
            f"read={mcp_timings.get('vepo_read_ms')}ms, live_detect={mcp_timings.get('live_detect_total_ms')}ms)",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step E: Parallel semantic lifting & compose (--fail-on-conflict)
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_e_errors: list[str] = []
        src_orig = (repo_dir / source_file).read_text(encoding="utf-8")
        src_a, src_b, marker_a, marker_b = make_disjoint_source_edits(src_orig, source_file)

        for dname in ("qa-lift-a", "qa-lift-b"):
            rc_n, out_n, err_n, _ = run_cmd([str(vepo_bin), "new", dname], cwd=repo_dir, env=base_env)
            if rc_n != 0:
                step_e_errors.append(f"vepo new {dname} failed: {err_n or out_n}")

        rc_ea, _, err_ea, edit_a_ms = run_cmd(
            [str(vepo_bin), "edit", "qa-lift-a", source_file, "--stdin"],
            cwd=repo_dir,
            env=base_env,
            stdin_data=src_a,
        )
        rc_eb, _, err_eb, edit_b_ms = run_cmd(
            [str(vepo_bin), "edit", "qa-lift-b", source_file, "--stdin"],
            cwd=repo_dir,
            env=base_env,
            stdin_data=src_b,
        )
        if rc_ea != 0:
            step_e_errors.append(f"vepo edit qa-lift-a {source_file} failed: {err_ea}")
        if rc_eb != 0:
            step_e_errors.append(f"vepo edit qa-lift-b {source_file} failed: {err_eb}")

        # Also test real pnpm-lock.yaml if present
        pnpm_lock_path = repo_dir / "pnpm-lock.yaml"
        pnpm_tested = False
        pnpm_a_key = None
        pnpm_b_key = None
        if pnpm_lock_path.is_file():
            pnpm_orig = pnpm_lock_path.read_text(encoding="utf-8")
            pnpm_edits = make_disjoint_pnpm_lock_edits(pnpm_orig)
            if pnpm_edits is not None:
                pnpm_tested = True
                pnpm_a, pnpm_b, pnpm_a_key, pnpm_b_key = pnpm_edits
                rc_pa, _, err_pa, _ = run_cmd(
                    [str(vepo_bin), "edit", "qa-lift-a", "pnpm-lock.yaml", "--stdin"],
                    cwd=repo_dir,
                    env=base_env,
                    stdin_data=pnpm_a,
                )
                rc_pb, _, err_pb, _ = run_cmd(
                    [str(vepo_bin), "edit", "qa-lift-b", "pnpm-lock.yaml", "--stdin"],
                    cwd=repo_dir,
                    env=base_env,
                    stdin_data=pnpm_b,
                )
                if rc_pa != 0:
                    step_e_errors.append(f"vepo edit qa-lift-a pnpm-lock.yaml failed: {err_pa}")
                if rc_pb != 0:
                    step_e_errors.append(f"vepo edit qa-lift-b pnpm-lock.yaml failed: {err_pb}")

        rc_comp, out_comp, err_comp, compose_ms = run_cmd(
            [str(vepo_bin), "compose", "qa-lift-a", "qa-lift-b", "--as", "qa-composed", "--fail-on-conflict"],
            cwd=repo_dir,
            env=base_env,
        )
        conflicts_json = None
        if rc_comp != 0:
            step_e_errors.append(
                f"vepo compose --fail-on-conflict failed (rc={rc_comp}): {out_comp.strip()[:300]} {err_comp.strip()[:300]}"
            )
            # Capture conflict diagnostics
            run_cmd(
                [str(vepo_bin), "compose", "qa-lift-a", "qa-lift-b", "--as", "qa-composed-diag"],
                cwd=repo_dir,
                env=base_env,
            )
            _, c_out, _, _ = run_cmd(
                [str(vepo_bin), "conflicts", "qa-composed-diag", "--json"],
                cwd=repo_dir,
                env=base_env,
            )
            conflicts_json = c_out.strip()[:1000]
        else:
            # Verify both edits present in composed source file
            rc_rd, out_rd, err_rd, _ = run_cmd(
                [str(vepo_bin), "read", "qa-composed", source_file],
                cwd=repo_dir,
                env=base_env,
            )
            if rc_rd != 0:
                step_e_errors.append(f"vepo read qa-composed {source_file} failed: {err_rd}")
            else:
                if marker_a not in out_rd:
                    step_e_errors.append(f"composed {source_file} missing marker_a ({marker_a})")
                if marker_b not in out_rd:
                    step_e_errors.append(f"composed {source_file} missing marker_b ({marker_b})")

            if pnpm_tested and pnpm_a_key and pnpm_b_key:
                rc_prd, out_prd, err_prd, _ = run_cmd(
                    [str(vepo_bin), "read", "qa-composed", "pnpm-lock.yaml"],
                    cwd=repo_dir,
                    env=base_env,
                )
                if rc_prd != 0:
                    step_e_errors.append(f"vepo read qa-composed pnpm-lock.yaml failed: {err_prd}")
                else:
                    if pnpm_a_key not in out_prd:
                        step_e_errors.append(f"composed pnpm-lock.yaml missing {pnpm_a_key}")
                    if pnpm_b_key not in out_prd:
                        step_e_errors.append(f"composed pnpm-lock.yaml missing {pnpm_b_key}")

        step_e = StepResult(
            name="E_semantic_lift_compose",
            passed=len(step_e_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={
                "source_file": source_file,
                "edit_a_ms": round(edit_a_ms, 1),
                "edit_b_ms": round(edit_b_ms, 1),
                "pnpm_lock_tested": pnpm_tested,
                "compose_ms": round(compose_ms, 1),
                "compose_rc": rc_comp,
                "conflicts_diag": conflicts_json,
            },
            errors=step_e_errors,
        )
        result["steps"]["E"] = step_e.__dict__
        print(
            f"  [Step E] {'PASS' if step_e.passed else 'FAIL'} "
            f"(file={source_file}, pnpm_lock={pnpm_tested}, compose={compose_ms:.0f}ms, rc={rc_comp})",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step F: Live `vepo mount --daemon` -> `--switch` -> `unmount` + `vepo doctor --json`
        # ------------------------------------------------------------------
        t0 = now_ms()
        step_f_errors: list[str] = []
        mount_marker_file = "VEPO_QA_MOUNT_MARKER.txt"
        for dname, content in (("qa-mount-a", "MOUNT_STATE=ALPHA\n"), ("qa-mount-b", "MOUNT_STATE=BETA\n")):
            run_cmd([str(vepo_bin), "new", dname], cwd=repo_dir, env=base_env)
            rc_me, _, err_me, _ = run_cmd(
                [str(vepo_bin), "edit", dname, mount_marker_file, "--stdin"],
                cwd=repo_dir,
                env=base_env,
                stdin_data=content,
            )
            if rc_me != 0:
                step_f_errors.append(f"edit {dname} failed: {err_me}")

        rc_mnt, out_mnt, err_mnt, mount_ms = run_cmd(
            [str(vepo_bin), "mount", "qa-mount-a", "--daemon", "--poll-ms", "40"],
            cwd=repo_dir,
            env=base_env,
            timeout=30.0,
        )
        mount_link = repo_dir / ".vepo" / "mounts" / "qa-mount-a"
        switch_ms = None
        unmount_ms = None
        if rc_mnt != 0:
            step_f_errors.append(f"vepo mount --daemon failed (rc={rc_mnt}): {out_mnt} {err_mnt}")
        else:
            mount_active = True
            marker_a_path = mount_link / mount_marker_file
            if not marker_a_path.is_file() or "MOUNT_STATE=ALPHA" not in marker_a_path.read_text(encoding="utf-8", errors="replace"):
                step_f_errors.append(f"daemon mount did not show MOUNT_STATE=ALPHA at {marker_a_path}")

            # Switch in-place to qa-mount-b
            t_sw = time.perf_counter()
            rc_sw, out_sw, err_sw, _ = run_cmd(
                [str(vepo_bin), "mount", "qa-mount-a", "--switch", "qa-mount-b"],
                cwd=repo_dir,
                env=base_env,
                timeout=30.0,
            )
            if rc_sw != 0:
                step_f_errors.append(f"vepo mount --switch failed (rc={rc_sw}): {out_sw} {err_sw}")
            else:
                switched = False
                deadline = time.perf_counter() + 8.0
                while time.perf_counter() < deadline:
                    if marker_a_path.is_file():
                        txt = marker_a_path.read_text(encoding="utf-8", errors="replace")
                        if "MOUNT_STATE=BETA" in txt:
                            switched = True
                            switch_ms = round((time.perf_counter() - t_sw) * 1000.0, 1)
                            break
                    time.sleep(0.04)
                if not switched:
                    step_f_errors.append("mount --switch did not transition to MOUNT_STATE=BETA within 8s")

            # Clean unmount
            rc_um, out_um, err_um, unmount_ms_raw = run_cmd(
                [str(vepo_bin), "unmount", "qa-mount-a"],
                cwd=repo_dir,
                env=base_env,
                timeout=30.0,
            )
            unmount_ms = round(unmount_ms_raw, 1)
            mount_active = False
            if rc_um != 0:
                step_f_errors.append(f"vepo unmount failed (rc={rc_um}): {out_um} {err_um}")
            elif mount_link.exists() or mount_link.is_symlink():
                step_f_errors.append(f"mount symlink still exists after unmount: {mount_link}")

        # vepo doctor --json
        rc_doc, out_doc, err_doc, doctor_ms = run_cmd(
            [str(vepo_bin), "doctor", "--json"],
            cwd=repo_dir,
            env=base_env,
            timeout=30.0,
        )
        doctor_parsed = None
        if rc_doc != 0:
            step_f_errors.append(f"vepo doctor --json failed (rc={rc_doc}): {out_doc[:300]} {err_doc[:300]}")
        else:
            try:
                doctor_parsed = json.loads(out_doc)
            except json.JSONDecodeError as exc:
                step_f_errors.append(f"vepo doctor --json invalid JSON: {exc}; raw={out_doc[:200]}")

        step_f = StepResult(
            name="F_mount_switch_doctor",
            passed=len(step_f_errors) == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={
                "mount_ms": round(mount_ms, 1),
                "switch_ms": switch_ms,
                "unmount_ms": unmount_ms,
                "doctor_ms": round(doctor_ms, 1),
                "doctor_rc": rc_doc,
                "doctor_ok": doctor_parsed is not None,
            },
            errors=step_f_errors,
        )
        result["steps"]["F"] = step_f.__dict__
        print(
            f"  [Step F] {'PASS' if step_f.passed else 'FAIL'} "
            f"(mount={mount_ms:.0f}ms, switch={switch_ms}ms, unmount={unmount_ms}ms, doctor={doctor_ms:.0f}ms)",
            flush=True,
        )

        # ------------------------------------------------------------------
        # Step G: Zero host mutation check
        # ------------------------------------------------------------------
        t0 = now_ms()
        host_snapshot_after = snapshot_host_hashes(repo_dir)
        mutations = diff_snapshots(host_snapshot_before, host_snapshot_after)
        total_muts = len(mutations["added"]) + len(mutations["removed"]) + len(mutations["modified"])
        step_g_errors: list[str] = []
        if total_muts > 0:
            step_g_errors.append(
                f"Host mutations detected: added={mutations['added'][:5]}, "
                f"removed={mutations['removed'][:5]}, modified={mutations['modified'][:5]}"
            )
        step_g = StepResult(
            name="G_zero_host_mutation",
            passed=total_muts == 0,
            duration_ms=round(now_ms() - t0, 1),
            details={"total_mutations": total_muts, "mutations": mutations},
            errors=step_g_errors,
        )
        result["steps"]["G"] = step_g.__dict__
        print(
            f"  [Step G] {'PASS' if step_g.passed else 'FAIL'} (host_mutations={total_muts})",
            flush=True,
        )

        # Aggregate pass/fail and bugs
        for step_key, step_obj in result["steps"].items():
            if not step_obj["passed"]:
                result["passed"] = False
                for err in step_obj["errors"]:
                    result["bugs"].append(f"[{spec.short_name} Step {step_key}] {err}")

    except Exception as exc:
        result["passed"] = False
        result["bugs"].append(f"[{spec.short_name}] Unhandled exception: {exc}")
        print(f"  [ERROR] {exc}", flush=True)
    finally:
        if mount_active:
            run_cmd([str(vepo_bin), "unmount", "qa-mount-a"], cwd=repo_dir, env=base_env, timeout=15.0)
        for sname in created_slots:
            run_cmd([str(vepo_bin), "slot", "remove", sname], cwd=repo_dir, env=base_env, timeout=15.0)
        if not keep_temp:
            shutil.rmtree(run_root, ignore_errors=True)
        else:
            result["temp_dir"] = str(run_root)

    return result


def print_summary_table(results: list[dict[str, Any]]) -> None:
    print("\n" + "=" * 118)
    print("VEPO REAL OSS WORKFLOW QA & BENCHMARK SUMMARY")
    print("=" * 118)
    header = (
        f"{'Repo':<19} {'Status':<6} {'Files':>6} {'Init':>7} {'Cold':>7} {'4xWave':>8} "
        f"{'APFS Δ4x':>9} {'rg Hit':>7} {'rg Shim/Real':>14} {'MCP Live':>9} {'Compose':>8} {'Switch':>8} {'Mut':>4}"
    )
    print(header)
    print("-" * 118)
    for r in results:
        st = r["steps"]
        b = st.get("B", {}).get("details", {})
        c = st.get("C", {}).get("details", {})
        d = st.get("D", {}).get("details", {})
        e = st.get("E", {}).get("details", {})
        f = st.get("F", {}).get("details", {})
        g = st.get("G", {}).get("details", {})

        status = "PASS" if r["passed"] else "FAIL"
        files = r.get("tracked_files", 0)
        init_s = f"{b.get('init_ms', '-'):.0f}ms" if isinstance(b.get("init_ms"), (int, float)) else "-"
        cold_s = f"{b.get('cold_slot_ms', '-'):.0f}ms" if isinstance(b.get("cold_slot_ms"), (int, float)) else "-"
        wave_s = f"{b.get('wave_4x_ms', '-'):.0f}ms" if isinstance(b.get("wave_4x_ms"), (int, float)) else "-"
        apfs_s = f"{b.get('apfs_delta_4x_kb', '-')}KB" if b.get("apfs_delta_4x_kb") is not None else "-"
        hit_s = f"{c.get('hit_rate', 0)*100:.0f}%" if "hit_rate" in c else "-"
        rg_s = f"{c.get('shim_median_ms', '-')} / {c.get('real_median_ms', '-')}"
        mcp_s = f"{d.get('live_detect_total_ms', '-')}ms" if d.get("live_detect_total_ms") is not None else "MISS"
        comp_s = f"{e.get('compose_ms', '-'):.0f}ms" if isinstance(e.get("compose_ms"), (int, float)) else "-"
        if st.get("E", {}).get("passed") is False:
            comp_s = f"FAIL"
        sw_s = f"{f.get('switch_ms', '-')}ms" if f.get("switch_ms") is not None else "FAIL"
        mut_s = str(g.get("total_mutations", "-"))

        print(
            f"{r['repo']:<19} {status:<6} {files:>6} {init_s:>7} {cold_s:>7} {wave_s:>8} "
            f"{apfs_s:>9} {hit_s:>7} {rg_s:>14} {mcp_s:>9} {comp_s:>8} {sw_s:>8} {mut_s:>4}"
        )
    print("=" * 118)

    all_bugs = [bug for r in results for bug in r.get("bugs", [])]
    if all_bugs:
        print(f"\nOBSERVED FAILURES / BUGS ({len(all_bugs)}):")
        for bug in all_bugs:
            print(f"  - {bug}")
    else:
        print("\nALL REPOS PASSED ALL 7 STEPS WITH 0 FAILURES.")


def select_repos(repos_arg: str | None) -> list[RepoSpec]:
    if not repos_arg:
        return list(REPO_SPECS)
    wanted = {tok.strip().lower() for tok in repos_arg.split(",") if tok.strip()}
    selected = [
        spec
        for spec in REPO_SPECS
        if spec.short_name.lower() in wanted or spec.slug.lower() in wanted
    ]
    if not selected:
        valid = ", ".join(f"{s.short_name} ({s.slug})" for s in REPO_SPECS)
        raise SystemExit(f"No matching repos for --repos={repos_arg!r}. Valid options: {valid}")
    return selected


def main() -> int:
    parser = argparse.ArgumentParser(description="Real OSS repository workflow QA & benchmark suite for vepo")
    parser.add_argument("--repos", default=None, help="Comma-separated list of repos (short name or owner/name)")
    parser.add_argument("--vepo", default=DEFAULT_VEPO_BIN, help=f"Path to vepo binary (default: {DEFAULT_VEPO_BIN})")
    parser.add_argument("--json-out", default=None, help="Write structured JSON results to this path")
    parser.add_argument("--cache-dir", default=DEFAULT_CACHE_DIR, help=f"Git clone cache dir (default: {DEFAULT_CACHE_DIR})")
    parser.add_argument("--keep-temp", action="store_true", help="Keep per-repo temp directories for debugging")
    args = parser.parse_args()

    vepo_bin = Path(args.vepo).resolve()
    if not vepo_bin.is_file():
        print(f"ERROR: vepo binary not found at {vepo_bin}", file=sys.stderr)
        return 1

    cache_dir = Path(args.cache_dir)
    real_rg = find_real_rg(vepo_bin)
    specs = select_repos(args.repos)
    print(f"vepo_bin : {vepo_bin}")
    print(f"real_rg  : {real_rg}")
    print(f"cache_dir: {cache_dir}")
    print(f"repos    : {', '.join(s.slug for s in specs)}", flush=True)

    results = [
        run_repo_suite(spec, vepo_bin, cache_dir, real_rg, keep_temp=args.keep_temp)
        for spec in specs
    ]
    print_summary_table(results)

    if args.json_out:
        out_path = Path(args.json_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "vepo_bin": str(vepo_bin),
                    "real_rg": real_rg,
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "results": results,
                    "load": bench_guard.record(),
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        print(f"\nWrote JSON results to {out_path}")

    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("oss_workflow_qa", main))
