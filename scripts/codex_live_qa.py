#!/usr/bin/env python3
"""
On-demand Self-Grading Live QA Suite for `vepo` against the REAL installed `codex` CLI binary.

Battle-tests transparent Codex shim workflows, MCP server integration, `rg` fast-path shim,
dirty-host monorepo isolation, multi-file AST capture, parallel same-file Codex agents +
semantic composition + speculative land queue, utility passthrough & failed-run auto-drop,
`scripts/vepo-codex`, and manual warm slots.

Safety & Isolation:
  - Always runs inside a fresh `tempfile.TemporaryDirectory(prefix="vepo-codex-live-qa-")`.
  - Uses a temporary `--shim-dir`, isolated `CODEX_HOME`, `VEPO_SKELETON_DIR`, and `VEPO_INDEX_DIR`.
  - Copies `~/.codex/auth.json` (if present) into the isolated `CODEX_HOME` and NEVER mutates
    `~/.local/bin/codex`, `~/.local/bin/rg`, `~/.codex/config.toml`, or `~/.codex/hooks.json`.
  - Runs `codex exec --json` in its own process group with both total and inactivity-stall
    watchdogs (`os.killpg` cleanup on hang/timeout).
  - Automatically cleans up all temporary directories on exit.

Usage:
  python3 scripts/codex_live_qa.py
  python3 scripts/codex_live_qa.py --only s1_shim_single_edit_and_land,s_messy_monorepo
  python3 scripts/codex_live_qa.py --compare-baseline --json-report /tmp/qa-report.json
  python3 scripts/codex_live_qa.py --dry-run
  python3 scripts/codex_live_qa.py --self-test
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
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any, Callable

from queue_land import queue_then_land  # scripts/ is on sys.path when run as a script


REPO_ROOT = Path(__file__).resolve().parent.parent
VEPO_CODEX_SCRIPT = REPO_ROOT / "scripts" / "vepo-codex"

STRIPPED_VEPO_ENV_VARS: tuple[str, ...] = (
    "VEPO_BASE",
    "VEPO_DELTA",
    "VEPO_LEASE_SOCK",
    "VEPO_NO_RG_SHIM",
    "VEPO_NO_SHIM",
    "VEPO_PORT_OFFSET",
    "VEPO_REAL_RG",
    "VEPO_RG_SHIM_LOG",
    "VEPO_SHIM_LOG",
    "VEPO_SLOT",
    "VEPO_SLOT_DIR",
    "VEPO_TASK",
)

SHIM_LOG_RE = re.compile(r"task=(\S+)\s+rc=(-?\d+)\s+rm_rc=(-?\d+)")


@dataclass(frozen=True)
class Config:
    vepo_bin: Path
    codex_bin: Path
    model: str
    reasoning_effort: str
    timeout_s: float = 90.0
    stall_timeout_s: float = 30.0
    compare_baseline: bool = False
    json_report: Path | None = None


@dataclass
class Telemetry:
    mcp_calls: int = 0
    mcp_errors: int = 0
    rg_fast_path_hits: int = 0
    rg_fallbacks: int = 0
    shim_rm_rc: int | None = None
    host_diff_files: int = 0
    codex_exit_code: int | None = None
    last_events: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class StreamRunResult:
    returncode: int
    stdout: str
    stderr: str
    duration_s: float
    events: list[dict[str, Any]] = field(default_factory=list)
    last_events: list[str] = field(default_factory=list)
    timed_out: bool = False
    stalled: bool = False
    mcp_calls: int = 0
    mcp_errors: int = 0
    mcp_error_details: list[str] = field(default_factory=list)


@dataclass
class BaselineResult:
    passed: bool
    duration_s: float
    exit_code: int
    detail: str
    mcp_calls: int = 0
    mcp_errors: int = 0
    rg_fast_path_hits: int = 0
    rg_fallbacks: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScenarioResult:
    name: str
    passed: bool
    duration_s: float
    detail: str
    notes: list[str] = field(default_factory=list)
    telemetry: Telemetry = field(default_factory=Telemetry)
    baseline: BaselineResult | None = None

    def to_dict(self) -> dict[str, Any]:
        data = {
            "name": self.name,
            "passed": self.passed,
            "duration_s": round(self.duration_s, 3),
            "detail": self.detail,
            "notes": self.notes,
            "telemetry": self.telemetry.to_dict(),
        }
        if self.baseline is not None:
            data["baseline"] = self.baseline.to_dict()
        return data


@dataclass(frozen=True)
class ScenarioSpec:
    name: str
    run_fn: Callable[[Path, Config], tuple[str, list[str], Telemetry]]
    baseline_fn: Callable[[Path, Config], BaselineResult]


class CheckError(AssertionError):
    """Raised when a scenario assertion fails with actionable diagnostic context."""


def snippet(text: str, limit: int = 500) -> str:
    cleaned = text.strip()
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[:limit] + f"... <truncated {len(cleaned) - limit} chars>"


# ---------------------------------------------------------------------------
# Directory-hash snapshots & telemetry log parsers
# ---------------------------------------------------------------------------
def snapshot_tree(
    root: Path,
    ignore_dirs: tuple[str, ...] = (".git", ".vepo"),
) -> dict[str, str]:
    """Compute a deterministic relative-path -> digest map of every file under `root`."""
    ignored = set(ignore_dirs)
    snap: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in ignored)
        base = Path(dirpath)
        for name in sorted(filenames):
            full = base / name
            rel = full.relative_to(root).as_posix()
            if full.is_symlink():
                snap[rel] = f"symlink:{os.readlink(full)}"
            else:
                h = hashlib.sha256()
                with full.open("rb") as fh:
                    for chunk in iter(lambda: fh.read(65536), b""):
                        h.update(chunk)
                snap[rel] = h.hexdigest()
    return snap


def diff_tree_snapshots(before: dict[str, str], after: dict[str, str]) -> list[str]:
    """Return sorted relative paths added, removed, or modified between two snapshots."""
    changed: list[str] = []
    for path in sorted(set(before) | set(after)):
        if before.get(path) != after.get(path):
            changed.append(path)
    return changed


def parse_rg_shim_log(log_path: Path) -> tuple[int, int, list[dict[str, Any]]]:
    """Parse `VEPO_RG_SHIM_LOG` JSONL and return (fast_path_hits, fallbacks, records)."""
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


def parse_shim_log(log_path: Path) -> tuple[int | None, list[dict[str, Any]]]:
    """Parse `VEPO_SHIM_LOG` and return (max_rm_rc_or_None, records)."""
    if not log_path.is_file():
        return None, []
    records: list[dict[str, Any]] = []
    for raw in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = SHIM_LOG_RE.search(line)
        if not m:
            continue
        records.append(
            {
                "task": m.group(1),
                "rc": int(m.group(2)),
                "rm_rc": int(m.group(3)),
                "raw": line,
            }
        )
    if not records:
        return None, []
    max_rm_rc = max(r["rm_rc"] for r in records)
    return max_rm_rc, records


def _format_event_summary(ev: dict[str, Any]) -> str:
    ev_type = str(ev.get("type", "unknown"))
    item = ev.get("item")
    if isinstance(item, dict):
        item_type = item.get("type", "")
        parts = [ev_type, str(item_type)]
        if item.get("server") or item.get("tool"):
            parts.append(f"{item.get('server', '')}.{item.get('tool', '')}".strip("."))
        elif item.get("command"):
            parts.append(snippet(str(item.get("command")), 80))
        elif item.get("text"):
            parts.append(snippet(str(item.get("text")), 80))
        if item.get("status"):
            parts.append(f"status={item['status']}")
        if item.get("error"):
            parts.append(f"error={snippet(str(item['error']), 80)}")
        return " ".join(p for p in parts if p)
    if ev.get("message"):
        return f"{ev_type}: {snippet(str(ev['message']), 100)}"
    if ev.get("error"):
        return f"{ev_type}: {snippet(str(ev['error']), 100)}"
    return ev_type


def parse_codex_events(
    stdout_lines: list[str],
) -> tuple[list[dict[str, Any]], int, int, list[str], list[str]]:
    """
    Parse `codex exec --json` JSONL lines.

    Returns:
      (events, mcp_calls, mcp_errors, mcp_error_details, last_5_event_summaries)
    """
    events: list[dict[str, Any]] = []
    seen_mcp_ids: set[str] = set()
    errored_mcp_ids: set[str] = set()
    anon_mcp_calls = 0
    anon_mcp_errors = 0
    mcp_error_details: list[str] = []

    for raw in stdout_lines:
        line = raw.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        events.append(ev)

        ev_type = str(ev.get("type", ""))
        item = ev.get("item")
        if isinstance(item, dict):
            item_type = str(item.get("type", ""))
            if item_type == "mcp_tool_call" or "mcp" in item_type:
                item_id = str(item.get("id") or "")
                if item_id:
                    seen_mcp_ids.add(item_id)
                elif ev_type in ("item.completed", "item.started"):
                    anon_mcp_calls += 1

                result_obj = item.get("result")
                result_is_err = isinstance(result_obj, dict) and bool(
                    result_obj.get("isError") or result_obj.get("is_error")
                )
                has_err = (
                    item.get("status") == "failed"
                    or bool(item.get("error"))
                    or bool(item.get("is_error"))
                    or result_is_err
                )
                if has_err:
                    if item_id:
                        if item_id not in errored_mcp_ids:
                            errored_mcp_ids.add(item_id)
                            mcp_error_details.append(_format_event_summary(ev))
                    else:
                        anon_mcp_errors += 1
                        mcp_error_details.append(_format_event_summary(ev))
        elif "mcp" in ev_type.lower() and ("error" in ev_type.lower() or "fail" in ev_type.lower()):
            anon_mcp_errors += 1
            mcp_error_details.append(_format_event_summary(ev))

    mcp_calls = len(seen_mcp_ids) + anon_mcp_calls
    mcp_errors = len(errored_mcp_ids) + anon_mcp_errors
    last_5 = [_format_event_summary(e) for e in events[-5:]]
    return events, mcp_calls, mcp_errors, mcp_error_details, last_5


def collect_telemetry(
    sandbox_root: Path,
    scenario_name: str,
    runs: list[StreamRunResult],
    host_diff_files: int,
) -> Telemetry:
    rg_log = sandbox_root / f"rg-{scenario_name}.jsonl"
    shim_log = sandbox_root / "shim.log"
    rg_fast, rg_fall, _ = parse_rg_shim_log(rg_log)
    shim_rm_rc, _ = parse_shim_log(shim_log)

    last_events: list[str] = []
    for run in runs:
        last_events.extend(run.last_events)

    exit_code: int | None = None
    if runs:
        non_zero = [r.returncode for r in runs if r.returncode != 0]
        exit_code = non_zero[0] if non_zero else 0

    return Telemetry(
        mcp_calls=sum(r.mcp_calls for r in runs),
        mcp_errors=sum(r.mcp_errors for r in runs),
        rg_fast_path_hits=rg_fast,
        rg_fallbacks=rg_fall,
        shim_rm_rc=shim_rm_rc,
        host_diff_files=host_diff_files,
        codex_exit_code=exit_code,
        last_events=last_events[-5:],
    )


def format_telemetry_notes(tel: Telemetry) -> list[str]:
    notes = [
        f"mcp_calls={tel.mcp_calls}",
        f"mcp_errors={tel.mcp_errors}",
        f"rg_fast_path_hits={tel.rg_fast_path_hits}",
        f"rg_fallbacks={tel.rg_fallbacks}",
        f"host_diff_files={tel.host_diff_files}",
    ]
    if tel.shim_rm_rc is not None:
        notes.append(f"shim_rm_rc={tel.shim_rm_rc}")
    return notes


# ---------------------------------------------------------------------------
# Process execution & streaming stall watchdog
# ---------------------------------------------------------------------------
def _terminate_process_group(proc: subprocess.Popen[str]) -> None:
    """Terminate an entire process group cleanly (SIGTERM -> grace -> SIGKILL)."""
    if proc.poll() is not None:
        return
    try:
        pgid = os.getpgid(proc.pid)
    except OSError:
        pgid = None

    if pgid is not None:
        try:
            os.killpg(pgid, signal.SIGTERM)
        except OSError:
            pass
    else:
        try:
            proc.terminate()
        except OSError:
            pass

    deadline = time.monotonic() + 2.0
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            return
        time.sleep(0.05)

    if pgid is not None:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except OSError:
            pass
    else:
        try:
            proc.kill()
        except OSError:
            pass

    try:
        proc.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        pass


def _vepo_slot_ls_diag(repo_dir: Path | None, cfg: Config | None, env: dict[str, str]) -> str:
    if repo_dir is None or cfg is None or not (repo_dir / ".vepo").exists():
        return "(no .vepo directory)"
    try:
        proc = subprocess.run(
            [str(cfg.vepo_bin), "slot", "ls"],
            cwd=str(repo_dir),
            env=env,
            text=True,
            capture_output=True,
            timeout=10.0,
        )
        out = (proc.stdout + proc.stderr).strip()
        return out if out else "(no active slots)"
    except Exception as exc:
        return f"(vepo slot ls failed: {exc})"


def run_streaming_codex(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    *,
    timeout_s: float = 90.0,
    stall_timeout_s: float = 30.0,
) -> StreamRunResult:
    """
    Run a `codex exec --json` command in its own process group, streaming stdout/stderr
    line-by-line with both a total timeout and an inactivity stall watchdog.
    """
    t0 = time.monotonic()
    proc = subprocess.Popen(
        cmd,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        start_new_session=True,
    )

    msg_queue: queue.Queue[tuple[str, str | None]] = queue.Queue()

    def _reader(stream: Any, tag: str) -> None:
        try:
            for line in iter(stream.readline, ""):
                msg_queue.put((tag, line))
        finally:
            try:
                stream.close()
            except OSError:
                pass
            msg_queue.put((f"{tag}_eof", None))

    t_out = threading.Thread(target=_reader, args=(proc.stdout, "stdout"), daemon=True)
    t_err = threading.Thread(target=_reader, args=(proc.stderr, "stderr"), daemon=True)
    t_out.start()
    t_err.start()

    stdout_lines: list[str] = []
    stderr_lines: list[str] = []
    stdout_eof = False
    stderr_eof = False
    timed_out = False
    stalled = False

    deadline = t0 + timeout_s
    last_activity = t0

    try:
        while not (stdout_eof and stderr_eof):
            now = time.monotonic()
            total_rem = deadline - now
            stall_rem = (last_activity + stall_timeout_s) - now

            if total_rem <= 0:
                timed_out = True
                _terminate_process_group(proc)
                break
            if stall_rem <= 0:
                stalled = True
                _terminate_process_group(proc)
                break

            wait_s = min(total_rem, stall_rem, 0.25)
            try:
                tag, payload = msg_queue.get(timeout=max(wait_s, 0.01))
            except queue.Empty:
                continue

            if tag == "stdout":
                assert payload is not None
                stdout_lines.append(payload)
                if payload.strip():
                    last_activity = time.monotonic()
            elif tag == "stderr":
                assert payload is not None
                stderr_lines.append(payload)
                if payload.strip():
                    last_activity = time.monotonic()
            elif tag == "stdout_eof":
                stdout_eof = True
            elif tag == "stderr_eof":
                stderr_eof = True
    finally:
        if proc.poll() is None:
            _terminate_process_group(proc)
        try:
            rc = proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            _terminate_process_group(proc)
            rc = proc.returncode if proc.returncode is not None else -9
        t_out.join(timeout=1.0)
        t_err.join(timeout=1.0)
        # Drain any lines buffered right before EOF/termination.
        while True:
            try:
                tag, payload = msg_queue.get_nowait()
            except queue.Empty:
                break
            if tag == "stdout" and payload is not None:
                stdout_lines.append(payload)
            elif tag == "stderr" and payload is not None:
                stderr_lines.append(payload)

    dt = time.monotonic() - t0
    events, mcp_calls, mcp_errors, mcp_err_details, last_5 = parse_codex_events(stdout_lines)
    return StreamRunResult(
        returncode=rc,
        stdout="".join(stdout_lines),
        stderr="".join(stderr_lines),
        duration_s=dt,
        events=events,
        last_events=last_5,
        timed_out=timed_out,
        stalled=stalled,
        mcp_calls=mcp_calls,
        mcp_errors=mcp_errors,
        mcp_error_details=mcp_err_details,
    )


def require_codex_ok(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    label: str,
    cfg: Config,
    *,
    repo_dir: Path | None = None,
) -> StreamRunResult:
    res = run_streaming_codex(
        cmd,
        cwd,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if res.timed_out or res.stalled or res.returncode != 0:
        reason = (
            f"STALLED after {cfg.stall_timeout_s:.1f}s of inactivity"
            if res.stalled
            else f"TIMED OUT after {cfg.timeout_s:.1f}s"
            if res.timed_out
            else f"failed (rc={res.returncode})"
        )
        events_fmt = (
            "\n    ".join(res.last_events) if res.last_events else "(no JSON events captured)"
        )
        slot_state = _vepo_slot_ls_diag(repo_dir or cwd, cfg, env)
        raise CheckError(
            f"{label} {reason} in {res.duration_s:.2f}s\n"
            f"  cmd:           {' '.join(cmd)}\n"
            f"  last 5 events:\n    {events_fmt}\n"
            f"  vepo slot ls:  {snippet(slot_state, 400)}\n"
            f"  stderr:        {snippet(res.stderr, 600)}"
        )
    return res


def run_cmd(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str],
    timeout_s: float = 90.0,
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
    timeout_s: float = 90.0,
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


# ---------------------------------------------------------------------------
# Isolated environment & fixture setup
# ---------------------------------------------------------------------------
def prepare_isolated_codex_home(
    sandbox_root: Path,
    *,
    real_home: Path | None = None,
) -> Path:
    """
    Create `<sandbox>/codex-home` and copy `~/.codex/auth.json` if present so
    real Codex can authenticate without mutating the user's `~/.codex/config.toml`.
    """
    codex_home = sandbox_root / "codex-home"
    codex_home.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(codex_home, 0o700)
    except OSError:
        pass

    src_home = real_home if real_home is not None else Path.home()
    src_auth = src_home / ".codex" / "auth.json"
    dst_auth = codex_home / "auth.json"
    if src_auth.is_file() and not dst_auth.exists():
        shutil.copy2(src_auth, dst_auth)
        try:
            os.chmod(dst_auth, 0o600)
        except OSError:
            pass
    return codex_home


def make_env(
    sandbox_root: Path,
    cfg: Config,
    *,
    shim_dir: Path | None = None,
    scenario_name: str = "run",
    extra: dict[str, str] | None = None,
    base_env: dict[str, str] | None = None,
    real_home: Path | None = None,
) -> dict[str, str]:
    env = dict(base_env if base_env is not None else os.environ)
    for key in STRIPPED_VEPO_ENV_VARS:
        env.pop(key, None)

    skeleton_dir = sandbox_root / "skeletons"
    index_dir = sandbox_root / "index"
    skeleton_dir.mkdir(parents=True, exist_ok=True)
    index_dir.mkdir(parents=True, exist_ok=True)

    codex_home = prepare_isolated_codex_home(sandbox_root, real_home=real_home)

    env["CODEX_HOME"] = str(codex_home)
    env["VEPO_SKELETON_DIR"] = str(skeleton_dir)
    env["VEPO_INDEX_DIR"] = str(index_dir)
    env["VEPO_BIN"] = str(cfg.vepo_bin)
    env["VEPO_REAL_CODEX"] = str(cfg.codex_bin)
    env["CODEX_BIN"] = str(cfg.codex_bin)
    env["VEPO_SHIM_LOG"] = str(sandbox_root / "shim.log")
    env["VEPO_RG_SHIM_LOG"] = str(sandbox_root / f"rg-{scenario_name}.jsonl")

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
        "--json",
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
    *,
    scenario_name: str,
    dirty_files: dict[str, str] | None = None,
) -> tuple[Path, Path, dict[str, str]]:
    """
    Create a git repo, optionally apply dirty/untracked/gitignored host files,
    run `vepo init`, and install BOTH:
      - `vepo setup codex --global --shim-dir <sandbox>/bin` (writing into isolated CODEX_HOME)
      - `vepo setup rg --shim-dir <sandbox>/bin`
    """
    repo_dir = sandbox_root / "repo"
    shim_dir = sandbox_root / "bin"
    shim_dir.mkdir(parents=True, exist_ok=True)

    env = make_env(sandbox_root, cfg, shim_dir=shim_dir, scenario_name=scenario_name)
    init_git_repo(repo_dir, files, env)

    if dirty_files:
        for rel_path, content in dirty_files.items():
            target = repo_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

    require_ok([str(cfg.vepo_bin), "init"], repo_dir, env, "vepo init")

    # `vepo setup codex --global` writes to `$HOME/.codex/{config.toml,hooks.json}`.
    # Point a temporary setup HOME's `.codex` symlink at our isolated `CODEX_HOME`
    # so `[mcp_servers.vepo]` is registered without ever touching the user's `~/.codex/`.
    setup_home = sandbox_root / "setup-home"
    setup_home.mkdir(parents=True, exist_ok=True)
    setup_dot_codex = setup_home / ".codex"
    if not setup_dot_codex.exists() and not setup_dot_codex.is_symlink():
        os.symlink(sandbox_root / "codex-home", setup_dot_codex)
    setup_env = dict(env, HOME=str(setup_home))

    require_ok(
        [str(cfg.vepo_bin), "setup", "codex", "--global", "--shim-dir", str(shim_dir)],
        repo_dir,
        setup_env,
        "vepo setup codex --global",
    )
    require_ok(
        [str(cfg.vepo_bin), "setup", "rg", "--shim-dir", str(shim_dir)],
        repo_dir,
        setup_env,
        "vepo setup rg",
    )

    codex_cfg_path = sandbox_root / "codex-home" / "config.toml"
    if not codex_cfg_path.is_file() or "[mcp_servers.vepo]" not in codex_cfg_path.read_text(encoding="utf-8"):
        raise CheckError(f"Expected [mcp_servers.vepo] in isolated {codex_cfg_path}")

    shim_path = shim_dir / "codex"
    if not shim_path.is_file() or not os.access(shim_path, os.X_OK):
        raise CheckError(f"Expected executable codex shim at {shim_path}")

    rg_shim_path = shim_dir / "rg"
    if not rg_shim_path.exists():
        raise CheckError(f"Expected rg shim at {rg_shim_path}")

    return repo_dir, shim_dir, env


def setup_plain_baseline_repo(
    sandbox_root: Path,
    cfg: Config,
    files: dict[str, str],
    *,
    scenario_name: str,
    dirty_files: dict[str, str] | None = None,
) -> tuple[Path, dict[str, str]]:
    """Create a plain git checkout with VEPO_NO_SHIM=1 and no vepo MCP/rg setup."""
    repo_dir = sandbox_root / "repo"
    env = make_env(
        sandbox_root,
        cfg,
        shim_dir=None,
        scenario_name=f"{scenario_name}-baseline",
        extra={"VEPO_NO_SHIM": "1", "VEPO_NO_RG_SHIM": "1"},
    )
    init_git_repo(repo_dir, files, env)
    if dirty_files:
        for rel_path, content in dirty_files.items():
            target = repo_dir / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
    return repo_dir, env


def assert_host_untouched(before: dict[str, str], repo_dir: Path, label: str) -> int:
    after = snapshot_tree(repo_dir)
    changed = diff_tree_snapshots(before, after)
    if changed:
        raise CheckError(
            f"Host tree modified before `vepo land` in {label} ({len(changed)} file(s)): "
            f"{changed[:10]}"
        )
    return 0


# ---------------------------------------------------------------------------
# Scenario 1: Single edit through transparent shim -> Tier-1 AST diff -> land
# ---------------------------------------------------------------------------
S1_MATH_TS = (
    "export function add(a: number, b: number): number {\n"
    "  return a + b;\n"
    "}\n\n"
    "export function subtract(a: number, b: number): number {\n"
    "  return a - b;\n"
    "}\n"
)
S1_TEST_MJS = (
    'import assert from "node:assert/strict";\n'
    'import * as math from "./math.ts";\n\n'
    "assert.equal(math.add(2, 3), 5);\n"
    "assert.equal(math.subtract(5, 2), 3);\n"
    'assert.equal(typeof math.multiply, "function", "multiply must be exported");\n'
    "assert.equal(math.multiply(3, 4), 12);\n"
    'console.log("s1 math.test.mjs OK");\n'
)
S1_PROMPT = (
    "Edit math.ts to add and export the following TypeScript function: "
    "`export function multiply(a: number, b: number): number { return a * b; }`. "
    "Keep existing functions intact. Do not edit math.test.mjs."
)


def s1_shim_single_edit_and_land(sandbox_root: Path, cfg: Config) -> tuple[str, list[str], Telemetry]:
    scenario = "s1_shim_single_edit_and_land"
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": S1_MATH_TS, "math.test.mjs": S1_TEST_MJS},
        scenario_name=scenario,
    )

    before_snap = snapshot_tree(repo_dir)
    task = "cx-s1"
    run_env = dict(env, VEPO_TASK=task)
    run_res = require_codex_ok(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, S1_PROMPT)],
        repo_dir,
        run_env,
        "codex exec (s1)",
        cfg,
        repo_dir=repo_dir,
    )

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [run_res], host_diff)
    if tel.shim_rm_rc not in (None, 0):
        raise CheckError(f"Expected shim_rm_rc == 0, got {tel.shim_rm_rc}")

    diff_out, _, _ = require_ok([str(cfg.vepo_bin), "diff", task], repo_dir, env, "vepo diff cx-s1")
    if "[T1] math.ts ::" not in diff_out:
        raise CheckError(f"Expected Tier-1 AST op `[T1] math.ts ::` in `vepo diff`, got:\n{snippet(diff_out, 800)}")
    if "multiply" not in diff_out:
        raise CheckError(f"Expected `multiply` in `vepo diff`, got:\n{snippet(diff_out, 800)}")

    require_ok([str(cfg.vepo_bin), "land", task, "--include-new"], repo_dir, env, "vepo land cx-s1")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s1)")

    notes = [
        f"codex_exec={run_res.duration_s:.2f}s",
        "tier1_ast_diff=true",
        f"node_test={test_out.strip()}",
        *format_telemetry_notes(tel),
    ]
    if "[vepo] saved Codex session" in run_res.stderr:
        notes.append("shim_banner=ok")
    return "shim captured Tier-1 AST edit, host untouched, landed & passed node test", notes, tel


def s1_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        {"math.ts": S1_MATH_TS, "math.test.mjs": S1_TEST_MJS},
        scenario_name="s1",
    )
    run_res = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S1_PROMPT)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if run_res.returncode != 0 or run_res.timed_out or run_res.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=run_res.returncode if run_res.returncode != 0 else 124,
            detail="baseline codex exec failed/stalled",
            mcp_calls=run_res.mcp_calls,
            mcp_errors=run_res.mcp_errors,
        )
    rc, _, err, _ = run_cmd(["node", "math.test.mjs"], repo_dir, env, timeout_s=30.0)
    return BaselineResult(
        passed=rc == 0,
        duration_s=time.perf_counter() - t0,
        exit_code=rc,
        detail="baseline ok" if rc == 0 else f"node test failed: {snippet(err, 200)}",
        mcp_calls=run_res.mcp_calls,
        mcp_errors=run_res.mcp_errors,
    )


# ---------------------------------------------------------------------------
# Scenario 2: Multi-file edit + new file + delete + `vepo run -- git ls-files`
# ---------------------------------------------------------------------------
S2_MATH_TS = (
    "export function add(a: number, b: number): number {\n"
    "  return a + b;\n"
    "}\n"
)
S2_LEGACY_TXT = "legacy file scheduled for removal\n"
S2_TEST_MJS = (
    'import assert from "node:assert/strict";\n'
    'import { add, doubleAdd } from "./math.ts";\n\n'
    "assert.equal(add(2, 3), 5);\n"
    "assert.equal(doubleAdd(2, 3), 10);\n"
    'console.log("s2 math.test.mjs OK");\n'
)
S2_PROMPT = (
    "Make these exact 3 file changes in the repository:\n"
    "1. Create a new file `src/helper.ts` with:\n"
    "   `export function scale(n: number, factor: number): number { return n * factor; }`\n"
    "2. Edit `math.ts` to import `{ scale }` from `'./src/helper.ts'` and export:\n"
    "   `export function doubleAdd(a: number, b: number): number { return scale(add(a, b), 2); }`\n"
    "3. Delete the file `legacy.txt`.\n"
    "Do not edit `math.test.mjs`."
)


def s2_shim_multifile_new_delete_git_ls(
    sandbox_root: Path, cfg: Config
) -> tuple[str, list[str], Telemetry]:
    scenario = "s2_shim_multifile_new_delete_git_ls"
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": S2_MATH_TS, "legacy.txt": S2_LEGACY_TXT, "math.test.mjs": S2_TEST_MJS},
        scenario_name=scenario,
    )

    before_snap = snapshot_tree(repo_dir)
    task = "cx-s2"
    run_env = dict(env, VEPO_TASK=task)
    run_res = require_codex_ok(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, S2_PROMPT)],
        repo_dir,
        run_env,
        "codex exec (s2)",
        cfg,
        repo_dir=repo_dir,
    )

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [run_res], host_diff)
    if tel.shim_rm_rc not in (None, 0):
        raise CheckError(f"Expected shim_rm_rc == 0, got {tel.shim_rm_rc}")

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

    require_ok([str(cfg.vepo_bin), "land", task, "--include-new"], repo_dir, env, "vepo land cx-s2")
    if not (repo_dir / "src" / "helper.ts").is_file():
        raise CheckError("src/helper.ts missing after `vepo land`")
    if (repo_dir / "legacy.txt").exists():
        raise CheckError("legacy.txt still exists after `vepo land`")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s2)")

    notes = [
        f"codex_exec={run_res.duration_s:.2f}s",
        "git_ls_files_has_src_helper_ts=true",
        "legacy_deleted=true",
        f"node_test={test_out.strip()}",
        *format_telemetry_notes(tel),
    ]
    return "new file + edit + delete captured, `git ls-files` sees src/helper.ts, landed & tested", notes, tel


def s2_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        {"math.ts": S2_MATH_TS, "legacy.txt": S2_LEGACY_TXT, "math.test.mjs": S2_TEST_MJS},
        scenario_name="s2",
    )
    run_res = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S2_PROMPT)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if run_res.returncode != 0 or run_res.timed_out or run_res.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=run_res.returncode if run_res.returncode != 0 else 124,
            detail="baseline codex exec failed/stalled",
            mcp_calls=run_res.mcp_calls,
            mcp_errors=run_res.mcp_errors,
        )
    ok = (repo_dir / "src" / "helper.ts").is_file() and not (repo_dir / "legacy.txt").exists()
    rc, _, err, _ = run_cmd(["node", "math.test.mjs"], repo_dir, env, timeout_s=30.0)
    passed = ok and rc == 0
    return BaselineResult(
        passed=passed,
        duration_s=time.perf_counter() - t0,
        exit_code=0 if passed else (rc or 1),
        detail="baseline ok" if passed else f"baseline check failed: {snippet(err, 200)}",
        mcp_calls=run_res.mcp_calls,
        mcp_errors=run_res.mcp_errors,
    )


# ---------------------------------------------------------------------------
# Scenario 3: Two parallel real `codex exec` on same file -> compose -> queue
# ---------------------------------------------------------------------------
S3_MATH_TS = (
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
S3_TEST_MJS = (
    'import assert from "node:assert/strict";\n'
    'import { greet, add, farewell } from "./math.ts";\n\n'
    'assert.equal(greet("vepo"), "HELLO VEPO!");\n'
    "assert.equal(add(2, 3), 5);\n"
    'assert.equal(farewell("vepo"), "GOODBYE VEPO!");\n'
    'console.log("s3 math.test.mjs OK");\n'
)
S3_PROMPT_A = (
    "In math.ts, update ONLY the `greet` function so it returns "
    "`HELLO ${name.toUpperCase()}!` (using a template literal). "
    "Do not modify `add`, `farewell`, or any other file."
)
S3_PROMPT_B = (
    "In math.ts, update ONLY the `farewell` function so it returns "
    "`GOODBYE ${name.toUpperCase()}!` (using a template literal). "
    "Do not modify `greet`, `add`, or any other file."
)


def s3_parallel_codex_same_file_compose_queue(
    sandbox_root: Path, cfg: Config
) -> tuple[str, list[str], Telemetry]:
    scenario = "s3_parallel_codex_same_file_compose_queue"
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"math.ts": S3_MATH_TS, "math.test.mjs": S3_TEST_MJS},
        scenario_name=scenario,
    )

    before_snap = snapshot_tree(repo_dir)
    env_a = dict(env, VEPO_TASK="cx-a")
    env_b = dict(env, VEPO_TASK="cx-b")

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_a = pool.submit(
            require_codex_ok,
            [str(shim_dir / "codex"), *codex_exec_args(cfg, S3_PROMPT_A)],
            repo_dir,
            env_a,
            "parallel codex cx-a (s3)",
            cfg,
            repo_dir=repo_dir,
        )
        fut_b = pool.submit(
            require_codex_ok,
            [str(shim_dir / "codex"), *codex_exec_args(cfg, S3_PROMPT_B)],
            repo_dir,
            env_b,
            "parallel codex cx-b (s3)",
            cfg,
            repo_dir=repo_dir,
        )
        res_a = fut_a.result()
        res_b = fut_b.result()
    parallel_dt = time.perf_counter() - t0

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [res_a, res_b], host_diff)
    if tel.shim_rm_rc not in (None, 0):
        raise CheckError(f"Expected shim_rm_rc == 0, got {tel.shim_rm_rc}")

    deltas = list_deltas(repo_dir, cfg, env)
    for expected in ("cx-a", "cx-b"):
        if expected not in deltas:
            raise CheckError(f"Expected delta `{expected}` in `vepo list`, got: {deltas}")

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

    # `vepo queue --land` is unavailable (exit 6): queue-check, then compose and land the accepted set.
    ql = queue_then_land(cfg.vepo_bin, ["cx-a", "cx-b"], ["node", "math.test.mjs"], repo_dir, env, strict=True)
    if ql.rc != 0 or not ql.landed_oid:
        raise CheckError(
            f"vepo queue cx-a cx-b -- node math.test.mjs, then compose + land, failed at {ql.stage} (rc={ql.rc})\n"
            f"  stdout: {snippet(ql.stdout)}\n"
            f"  stderr: {snippet(ql.stderr)}"
        )
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s3)")

    notes = [
        f"parallel_wall={parallel_dt:.2f}s",
        "compose_conflicts=0",
        "queue_then_land=ok (queue check is diagnostic; land is unattested)",
        f"node_test={test_out.strip()}",
        *format_telemetry_notes(tel),
    ]
    return "2 concurrent Codex agents edited same math.ts -> 0 conflicts -> queue check passed, landed", notes, tel


def s3_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    """Plain checkout cannot safely run 2 agents on the same file concurrently; run sequentially."""
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        {"math.ts": S3_MATH_TS, "math.test.mjs": S3_TEST_MJS},
        scenario_name="s3",
    )
    res_a = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S3_PROMPT_A)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if res_a.returncode != 0 or res_a.timed_out or res_a.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=res_a.returncode if res_a.returncode != 0 else 124,
            detail="baseline prompt A failed/stalled",
            mcp_calls=res_a.mcp_calls,
            mcp_errors=res_a.mcp_errors,
        )
    res_b = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S3_PROMPT_B)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if res_b.returncode != 0 or res_b.timed_out or res_b.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=res_b.returncode if res_b.returncode != 0 else 124,
            detail="baseline prompt B failed/stalled",
            mcp_calls=res_a.mcp_calls + res_b.mcp_calls,
            mcp_errors=res_a.mcp_errors + res_b.mcp_errors,
        )
    rc, _, err, _ = run_cmd(["node", "math.test.mjs"], repo_dir, env, timeout_s=30.0)
    return BaselineResult(
        passed=rc == 0,
        duration_s=time.perf_counter() - t0,
        exit_code=rc,
        detail="baseline sequential ok" if rc == 0 else f"node test failed: {snippet(err, 200)}",
        mcp_calls=res_a.mcp_calls + res_b.mcp_calls,
        mcp_errors=res_a.mcp_errors + res_b.mcp_errors,
    )


# ---------------------------------------------------------------------------
# Scenario 4: Utility passthrough + failed run exit code & auto-drop
# ---------------------------------------------------------------------------
def s4_shim_failed_and_utility_passthrough(
    sandbox_root: Path, cfg: Config
) -> tuple[str, list[str], Telemetry]:
    scenario = "s4_shim_failed_and_utility_passthrough"
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        {"README.md": "# vepo codex live qa\n"},
        scenario_name=scenario,
    )
    before_snap = snapshot_tree(repo_dir)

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
    fail_res = run_streaming_codex(
        [str(shim_dir / "codex"), "exec", "--json", "-m", "nonexistent-model-xyz", "--ephemeral", "hi"],
        repo_dir,
        fail_env,
        timeout_s=min(cfg.timeout_s, 60.0),
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if fail_res.timed_out or fail_res.stalled:
        raise CheckError(
            f"Expected fast failure for nonexistent model, but run stalled/timed out in {fail_res.duration_s:.2f}s"
        )
    if fail_res.returncode == 0:
        raise CheckError(
            f"Expected non-zero exit code for nonexistent model, got rc=0\n"
            f"  stdout: {snippet(fail_res.stdout)}\n  stderr: {snippet(fail_res.stderr)}"
        )

    deltas_after_fail = list_deltas(repo_dir, cfg, env)
    if deltas_after_fail:
        raise CheckError(
            f"Failed 0-op codex exec was not auto-dropped; `vepo list` contains: {deltas_after_fail}"
        )

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [fail_res], host_diff)
    if tel.shim_rm_rc not in (None, 0):
        raise CheckError(f"Expected shim_rm_rc == 0, got {tel.shim_rm_rc}")

    notes = [
        f"features_list={util_dt:.2f}s (0 deltas)",
        f"bad_model_rc={fail_res.returncode} ({fail_res.duration_s:.2f}s, 0 deltas)",
        *format_telemetry_notes(tel),
    ]
    return "utility passthrough clean; failing exec propagated rc!=0 and auto-dropped delta", notes, tel


def s4_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        {"README.md": "# vepo codex live qa\n"},
        scenario_name="s4",
    )
    rc_feat, out_feat, _, _ = run_cmd(
        [str(cfg.codex_bin), "features", "list"],
        repo_dir,
        env,
        timeout_s=30.0,
    )
    fail_res = run_streaming_codex(
        [str(cfg.codex_bin), "exec", "--json", "-m", "nonexistent-model-xyz", "--ephemeral", "hi"],
        repo_dir,
        env,
        timeout_s=min(cfg.timeout_s, 60.0),
        stall_timeout_s=cfg.stall_timeout_s,
    )
    passed = rc_feat == 0 and bool(out_feat.strip()) and fail_res.returncode != 0
    return BaselineResult(
        passed=passed,
        duration_s=time.perf_counter() - t0,
        exit_code=0 if passed else 1,
        detail="baseline ok" if passed else f"features rc={rc_feat}, bad_model rc={fail_res.returncode}",
        mcp_calls=fail_res.mcp_calls,
        mcp_errors=fail_res.mcp_errors,
    )


# ---------------------------------------------------------------------------
# Scenario 5: `scripts/vepo-codex` + manual `vepo slot create/sync/remove`
# ---------------------------------------------------------------------------
S5_MATH_TS = (
    "export function add(a: number, b: number): number {\n"
    "  return a + b;\n"
    "}\n"
)
S5_TEST_MJS = (
    'import assert from "node:assert/strict";\n'
    'import { add, triple, quadruple } from "./math.ts";\n\n'
    "assert.equal(add(1, 2), 3);\n"
    "assert.equal(triple(4), 12);\n"
    "assert.equal(quadruple(4), 16);\n"
    'console.log("s5 math.test.mjs OK");\n'
)
S5_PROMPT_WRAPPER = (
    "Edit math.ts to add and export: "
    "`export function triple(n: number): number { return n * 3; }`. "
    "Keep existing functions intact. Do not edit math.test.mjs."
)
S5_PROMPT_MANUAL = (
    "Edit math.ts to add and export: "
    "`export function quadruple(n: number): number { return n * 4; }`. "
    "Keep existing functions (`add` and `triple`) intact. Do not edit math.test.mjs."
)


def s5_vepo_codex_and_manual_slot_sync(
    sandbox_root: Path, cfg: Config
) -> tuple[str, list[str], Telemetry]:
    scenario = "s5_vepo_codex_and_manual_slot_sync"
    if not VEPO_CODEX_SCRIPT.is_file():
        raise CheckError(f"Missing helper script: {VEPO_CODEX_SCRIPT}")

    repo_dir = sandbox_root / "repo"
    shim_dir = sandbox_root / "bin"
    shim_dir.mkdir(parents=True, exist_ok=True)
    env = make_env(sandbox_root, cfg, shim_dir=shim_dir, scenario_name=scenario)
    init_git_repo(repo_dir, {"math.ts": S5_MATH_TS, "math.test.mjs": S5_TEST_MJS}, env)
    require_ok([str(cfg.vepo_bin), "init"], repo_dir, env, "vepo init (s5)")
    require_ok(
        [str(cfg.vepo_bin), "setup", "rg", "--shim-dir", str(shim_dir)],
        repo_dir,
        env,
        "vepo setup rg (s5)",
    )

    before_snap = snapshot_tree(repo_dir)

    # Part A: `scripts/vepo-codex` wrapper with real `codex`.
    wrap_res = require_codex_ok(
        [
            str(VEPO_CODEX_SCRIPT),
            "cx-wrapper",
            "--exec",
            "--",
            *codex_exec_args(cfg, S5_PROMPT_WRAPPER)[1:],  # `vepo-codex --exec` supplies `exec -C "$SLOT"`
        ],
        repo_dir,
        env,
        "scripts/vepo-codex cx-wrapper",
        cfg,
        repo_dir=repo_dir,
    )

    assert_host_untouched(before_snap, repo_dir, f"{scenario} (after vepo-codex)")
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

    manual_res = require_codex_ok(
        [str(cfg.codex_bin), "exec", "-C", str(slot_dir), *codex_exec_args(cfg, S5_PROMPT_MANUAL)[1:]],
        repo_dir,
        env,
        "codex exec -C <slot> (s5)",
        cfg,
        repo_dir=repo_dir,
    )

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

    require_ok([str(cfg.vepo_bin), "slot", "remove", "cx-manual"], repo_dir, env, "vepo slot remove cx-manual")
    ls_slots, _, _ = require_ok([str(cfg.vepo_bin), "slot", "ls"], repo_dir, env, "vepo slot ls")
    if "cx-manual" in ls_slots:
        raise CheckError(f"cx-manual still listed in `vepo slot ls` after remove:\n{ls_slots}")

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [wrap_res, manual_res], host_diff)

    require_ok([str(cfg.vepo_bin), "land", "cx-manual", "--include-new"], repo_dir, env, "vepo land cx-manual")
    test_out, _, _ = require_ok(["node", "math.test.mjs"], repo_dir, env, "node math.test.mjs (s5)")

    notes = [
        f"vepo_codex={wrap_res.duration_s:.2f}s",
        f"manual_slot_codex={manual_res.duration_s:.2f}s",
        "live_slot_sync=ok",
        "slot_removed=ok",
        f"node_test={test_out.strip()}",
        *format_telemetry_notes(tel),
    ]
    return "vepo-codex wrapper + manual slot create/sync/remove all verified & landed", notes, tel


def s5_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        {"math.ts": S5_MATH_TS, "math.test.mjs": S5_TEST_MJS},
        scenario_name="s5",
    )
    r1 = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S5_PROMPT_WRAPPER)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if r1.returncode != 0 or r1.timed_out or r1.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=r1.returncode if r1.returncode != 0 else 124,
            detail="baseline step 1 failed/stalled",
            mcp_calls=r1.mcp_calls,
            mcp_errors=r1.mcp_errors,
        )
    r2 = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, S5_PROMPT_MANUAL)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if r2.returncode != 0 or r2.timed_out or r2.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=r2.returncode if r2.returncode != 0 else 124,
            detail="baseline step 2 failed/stalled",
            mcp_calls=r1.mcp_calls + r2.mcp_calls,
            mcp_errors=r1.mcp_errors + r2.mcp_errors,
        )
    rc, _, err, _ = run_cmd(["node", "math.test.mjs"], repo_dir, env, timeout_s=30.0)
    return BaselineResult(
        passed=rc == 0,
        duration_s=time.perf_counter() - t0,
        exit_code=rc,
        detail="baseline ok" if rc == 0 else f"node test failed: {snippet(err, 200)}",
        mcp_calls=r1.mcp_calls + r2.mcp_calls,
        mcp_errors=r1.mcp_errors + r2.mcp_errors,
    )


# ---------------------------------------------------------------------------
# Scenario 6: Messy monorepo (dirty host + .vue/.ts/.rb + gitignored routes & node_modules)
# ---------------------------------------------------------------------------
MESSY_COMMITTED_FILES: dict[str, str] = {
    ".gitignore": "app/javascript/routes/\nnode_modules/\ntmp/\n",
    "app/javascript/components/BillingCard.vue": (
        "<template>\n"
        '  <div class="billing-card">\n'
        "    <h2>Billing Summary</h2>\n"
        "  </div>\n"
        "</template>\n"
    ),
    "app/javascript/utils/currency.ts": (
        "// VEPO_QA_CURRENCY_MARKER\n"
        "export function formatCurrency(cents: number): string {\n"
        "  return `$${(cents / 100).toFixed(2)}`;\n"
        "}\n"
    ),
    "app/models/invoice.rb": (
        "class Invoice\n"
        "  def initialize(total_cents)\n"
        "    @total_cents = total_cents\n"
        "  end\n\n"
        "  def total_dollars\n"
        "    @total_cents / 100.0\n"
        "  end\n"
        "end\n"
    ),
    "test_currency.mjs": (
        'import assert from "node:assert/strict";\n'
        'import * as currency from "./app/javascript/utils/currency.ts";\n\n'
        'assert.equal(currency.formatCurrency(1250), "$12.50");\n'
        'assert.equal(typeof currency.formatTaxRate, "function", "formatTaxRate must be exported");\n'
        'assert.equal(currency.formatTaxRate(825), "8.25%");\n'
        'console.log("messy_monorepo test_currency.mjs OK");\n'
    ),
}

MESSY_DIRTY_HOST_FILES: dict[str, str] = {
    # Unstaged edit to tracked .vue file
    "app/javascript/components/BillingCard.vue": (
        "<template>\n"
        '  <div class="billing-card">\n'
        "    <h2>Billing Summary</h2>\n"
        "    <p>HOST_UNSTAGED_DIRTY_SENTINEL</p>\n"
        "  </div>\n"
        "</template>\n"
    ),
    # Untracked scratch file on host
    "host_scratch.txt": "host untracked scratch\n",
    # Gitignored generated routes
    "app/javascript/routes/index.js": "export const routes = ['/billing', '/invoices'];\n",
    # Gitignored node_modules
    "node_modules/fake-pkg/index.js": "module.exports = { marker: 'NM_ONLY_SENTINEL' };\n",
}

# Prompt intentionally does NOT mention vepo so Codex uses natural search/edit workflows.
MESSY_PROMPT = (
    "Search this repository to find where `VEPO_QA_CURRENCY_MARKER` is defined. "
    "In that TypeScript file, add and export the function:\n"
    "`export function formatTaxRate(bps: number): string { return `${(bps / 100).toFixed(2)}%`; }`\n"
    "Keep all existing code intact and do not edit `test_currency.mjs`."
)


def s_messy_monorepo(sandbox_root: Path, cfg: Config) -> tuple[str, list[str], Telemetry]:
    scenario = "s_messy_monorepo"
    repo_dir, shim_dir, env = setup_repo_with_shim(
        sandbox_root,
        cfg,
        MESSY_COMMITTED_FILES,
        scenario_name=scenario,
        dirty_files=MESSY_DIRTY_HOST_FILES,
    )

    before_snap = snapshot_tree(repo_dir)
    task = "cx-messy"
    run_env = dict(env, VEPO_TASK=task)
    run_res = require_codex_ok(
        [str(shim_dir / "codex"), *codex_exec_args(cfg, MESSY_PROMPT)],
        repo_dir,
        run_env,
        "codex exec (s_messy_monorepo)",
        cfg,
        repo_dir=repo_dir,
    )

    host_diff = assert_host_untouched(before_snap, repo_dir, scenario)
    tel = collect_telemetry(sandbox_root, scenario, [run_res], host_diff)

    # Strict self-grading assertions for messy monorepo
    if tel.mcp_errors != 0:
        raise CheckError(
            f"Expected mcp_errors == 0 in {scenario}, got {tel.mcp_errors}: "
            f"{run_res.mcp_error_details}"
        )
    if tel.host_diff_files != 0:
        raise CheckError(f"Expected host_diff_files == 0, got {tel.host_diff_files}")
    if tel.shim_rm_rc != 0:
        raise CheckError(f"Expected shim_rm_rc == 0, got {tel.shim_rm_rc}")

    diff_out, _, _ = require_ok([str(cfg.vepo_bin), "diff", task], repo_dir, env, "vepo diff cx-messy")
    if "formatTaxRate" not in diff_out:
        raise CheckError(
            f"Expected `formatTaxRate` in `vepo diff {task}`, got:\n{snippet(diff_out, 800)}"
        )

    require_ok([str(cfg.vepo_bin), "land", task, "--include-new"], repo_dir, env, "vepo land cx-messy")

    # Verify dirty host files survived landing intact
    vue_text = (repo_dir / "app/javascript/components/BillingCard.vue").read_text(encoding="utf-8")
    if "HOST_UNSTAGED_DIRTY_SENTINEL" not in vue_text:
        raise CheckError("Dirty host BillingCard.vue edit was clobbered by `vepo land`!")
    if not (repo_dir / "host_scratch.txt").is_file():
        raise CheckError("Untracked host_scratch.txt was removed by `vepo land`!")
    if not (repo_dir / "app/javascript/routes/index.js").is_file():
        raise CheckError("Gitignored app/javascript/routes/index.js was removed by `vepo land`!")
    if not (repo_dir / "node_modules/fake-pkg/index.js").is_file():
        raise CheckError("Gitignored node_modules/fake-pkg/index.js was removed by `vepo land`!")

    test_out, _, _ = require_ok(["node", "test_currency.mjs"], repo_dir, env, "node test_currency.mjs")

    notes = [
        f"codex_exec={run_res.duration_s:.2f}s",
        "dirty_host_preserved=true",
        f"node_test={test_out.strip()}",
        *format_telemetry_notes(tel),
    ]
    return "messy monorepo search+edit captured with 0 MCP errors, 0 host diffs, shim_rm_rc=0", notes, tel


def s_messy_monorepo_baseline(sandbox_root: Path, cfg: Config) -> BaselineResult:
    t0 = time.perf_counter()
    repo_dir, env = setup_plain_baseline_repo(
        sandbox_root,
        cfg,
        MESSY_COMMITTED_FILES,
        scenario_name="s_messy_monorepo",
        dirty_files=MESSY_DIRTY_HOST_FILES,
    )
    run_res = run_streaming_codex(
        [str(cfg.codex_bin), *codex_exec_args(cfg, MESSY_PROMPT)],
        repo_dir,
        env,
        timeout_s=cfg.timeout_s,
        stall_timeout_s=cfg.stall_timeout_s,
    )
    if run_res.returncode != 0 or run_res.timed_out or run_res.stalled:
        return BaselineResult(
            passed=False,
            duration_s=time.perf_counter() - t0,
            exit_code=run_res.returncode if run_res.returncode != 0 else 124,
            detail="baseline codex exec failed/stalled",
            mcp_calls=run_res.mcp_calls,
            mcp_errors=run_res.mcp_errors,
        )
    rc, _, err, _ = run_cmd(["node", "test_currency.mjs"], repo_dir, env, timeout_s=30.0)
    return BaselineResult(
        passed=rc == 0,
        duration_s=time.perf_counter() - t0,
        exit_code=rc,
        detail="baseline ok" if rc == 0 else f"node test failed: {snippet(err, 200)}",
        mcp_calls=run_res.mcp_calls,
        mcp_errors=run_res.mcp_errors,
    )


SCENARIOS: list[ScenarioSpec] = [
    ScenarioSpec("s1_shim_single_edit_and_land", s1_shim_single_edit_and_land, s1_baseline),
    ScenarioSpec(
        "s2_shim_multifile_new_delete_git_ls",
        s2_shim_multifile_new_delete_git_ls,
        s2_baseline,
    ),
    ScenarioSpec(
        "s3_parallel_codex_same_file_compose_queue",
        s3_parallel_codex_same_file_compose_queue,
        s3_baseline,
    ),
    ScenarioSpec(
        "s4_shim_failed_and_utility_passthrough",
        s4_shim_failed_and_utility_passthrough,
        s4_baseline,
    ),
    ScenarioSpec(
        "s5_vepo_codex_and_manual_slot_sync",
        s5_vepo_codex_and_manual_slot_sync,
        s5_baseline,
    ),
    ScenarioSpec("s_messy_monorepo", s_messy_monorepo, s_messy_monorepo_baseline),
]


# ---------------------------------------------------------------------------
# Reporting & formatting
# ---------------------------------------------------------------------------
def format_baseline_table(results: list[ScenarioResult]) -> str:
    header = (
        f"{'Scenario':<42} {'Vepo(s)':>8} {'Base(s)':>8} {'VepoRC':>6} {'BaseRC':>6} "
        f"{'MCP(c/e)':>9} {'rg(f/fb)':>9}"
    )
    sep = "-" * len(header)
    lines = ["Baseline A/B Comparison (vepo vs VEPO_NO_SHIM=1 plain checkout)", sep, header, sep]
    for r in results:
        v_rc = 0 if r.passed else (r.telemetry.codex_exit_code or 1)
        mcp_str = f"{r.telemetry.mcp_calls}/{r.telemetry.mcp_errors}"
        rg_str = f"{r.telemetry.rg_fast_path_hits}/{r.telemetry.rg_fallbacks}"
        if r.baseline is not None:
            b_time = f"{r.baseline.duration_s:8.2f}"
            b_rc = f"{r.baseline.exit_code:6d}"
        else:
            b_time = f"{'n/a':>8}"
            b_rc = f"{'n/a':>6}"
        lines.append(
            f"{r.name:<42} {r.duration_s:8.2f} {b_time} {v_rc:6d} {b_rc} "
            f"{mcp_str:>9} {rg_str:>9}"
        )
    lines.append(sep)
    return "\n".join(lines)


def write_json_report(
    report_path: Path,
    cfg: Config,
    results: list[ScenarioResult],
    total_dt: float,
) -> None:
    passed_count = sum(1 for r in results if r.passed)
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "config": {
            "vepo": str(cfg.vepo_bin),
            "codex": str(cfg.codex_bin),
            "model": cfg.model,
            "reasoning_effort": cfg.reasoning_effort,
            "timeout_s": cfg.timeout_s,
            "stall_timeout_s": cfg.stall_timeout_s,
            "compare_baseline": cfg.compare_baseline,
        },
        "summary": {
            "total": len(results),
            "passed": passed_count,
            "failed": len(results) - passed_count,
            "duration_s": round(total_dt, 3),
        },
        "scenarios": [r.to_dict() for r in results],
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Deterministic offline self-test (`--self-test`)
# ---------------------------------------------------------------------------
def run_self_test() -> int:
    print("Running codex_live_qa.py deterministic self-test...")
    with tempfile.TemporaryDirectory(prefix="vepo-qa-selftest-") as tmp_str:
        tmp = Path(tmp_str)
        dummy_cfg = Config(
            vepo_bin=tmp / "vepo",
            codex_bin=tmp / "codex",
            model="test-model",
            reasoning_effort="low",
            timeout_s=90.0,
            stall_timeout_s=30.0,
        )

        # 1. Env stripping & isolated CODEX_HOME auth copy
        fake_real_home = tmp / "real-home"
        (fake_real_home / ".codex").mkdir(parents=True)
        (fake_real_home / ".codex" / "auth.json").write_text('{"token":"secret"}\n', encoding="utf-8")
        (fake_real_home / ".codex" / "config.toml").write_text("original = true\n", encoding="utf-8")

        dirty_parent_env = {
            "PATH": "/usr/bin:/bin",
            "VEPO_DELTA": "leaked-delta",
            "VEPO_LEASE_SOCK": "/tmp/leaked.sock",
            "VEPO_NO_RG_SHIM": "1",
            "VEPO_REAL_RG": "/tmp/fake-rg",
            "VEPO_SLOT": "leaked-slot",
            "VEPO_SLOT_DIR": "/tmp/leaked-slot-dir",
            "VEPO_TASK": "leaked-task",
            "VEPO_NO_SHIM": "1",
        }
        sandbox = tmp / "sandbox1"
        env = make_env(
            sandbox,
            dummy_cfg,
            shim_dir=sandbox / "bin",
            scenario_name="s_test",
            base_env=dirty_parent_env,
            real_home=fake_real_home,
        )
        for leaked in (
            "VEPO_DELTA",
            "VEPO_LEASE_SOCK",
            "VEPO_NO_RG_SHIM",
            "VEPO_REAL_RG",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_TASK",
            "VEPO_NO_SHIM",
        ):
            assert leaked not in env, f"{leaked} was not stripped!"
        assert env["CODEX_HOME"] == str(sandbox / "codex-home")
        assert (sandbox / "codex-home" / "auth.json").read_text(encoding="utf-8") == '{"token":"secret"}\n'
        assert (fake_real_home / ".codex" / "config.toml").read_text(encoding="utf-8") == "original = true\n"
        assert env["VEPO_RG_SHIM_LOG"] == str(sandbox / "rg-s_test.jsonl")
        assert env["VEPO_SHIM_LOG"] == str(sandbox / "shim.log")
        print("  [PASS] make_env stripping & isolated CODEX_HOME")

        # 2. Directory-hash snapshot & host_diff_files
        tree = tmp / "tree"
        (tree / ".git").mkdir(parents=True)
        (tree / ".vepo").mkdir(parents=True)
        (tree / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
        (tree / "a.ts").write_text("export const a = 1;\n", encoding="utf-8")
        (tree / "b.ts").write_text("export const b = 2;\n", encoding="utf-8")
        snap1 = snapshot_tree(tree)
        (tree / ".git" / "HEAD").write_text("changed-ignored\n", encoding="utf-8")
        (tree / ".vepo" / "state").write_text("ignored\n", encoding="utf-8")
        assert diff_tree_snapshots(snap1, snapshot_tree(tree)) == []
        (tree / "a.ts").write_text("export const a = 99;\n", encoding="utf-8")
        (tree / "b.ts").unlink()
        (tree / "c.ts").write_text("new\n", encoding="utf-8")
        assert diff_tree_snapshots(snap1, snapshot_tree(tree)) == ["a.ts", "b.ts", "c.ts"]
        print("  [PASS] snapshot_tree & diff_tree_snapshots")

        # 3. RG shim & Codex shim log parsers
        rg_log = tmp / "rg.jsonl"
        rg_log.write_text(
            '{"mode":"fast_path","reason":"ok","ms":1.2,"args":["foo"]}\n'
            '{"mode":"fast_path","reason":"ok","ms":0.9,"args":["bar"]}\n'
            '{"mode":"fallback","reason":"unsupported_args","ms":0.2,"args":["-P","x"]}\n',
            encoding="utf-8",
        )
        fast, fall, recs = parse_rg_shim_log(rg_log)
        assert (fast, fall, len(recs)) == (2, 1, 3)

        shim_log = tmp / "shim.log"
        shim_log.write_text(
            "2026-12-11T00:00:00Z repo=/tmp/r task=cx-1 rc=0 rm_rc=0\n"
            "2026-12-11T00:00:05Z repo=/tmp/r task=cx-2 rc=0 rm_rc=2\n",
            encoding="utf-8",
        )
        rm_rc, shim_recs = parse_shim_log(shim_log)
        assert rm_rc == 2 and len(shim_recs) == 2
        print("  [PASS] parse_rg_shim_log & parse_shim_log")

        # 4. Codex JSONL event parser (MCP calls & errors)
        sample_events = [
            '{"type":"thread.started","thread_id":"t1"}',
            '{"type":"item.started","item":{"id":"m1","type":"mcp_tool_call","server":"vepo","tool":"search","status":"in_progress"}}',
            '{"type":"item.completed","item":{"id":"m1","type":"mcp_tool_call","server":"vepo","tool":"search","status":"completed"}}',
            '{"type":"item.completed","item":{"id":"m2","type":"mcp_tool_call","server":"vepo","tool":"read","status":"failed","error":"boom"}}',
            '{"type":"turn.completed"}',
        ]
        evs, calls, errs, err_details, last5 = parse_codex_events(sample_events)
        assert len(evs) == 5 and calls == 2 and errs == 1 and len(err_details) == 1 and len(last5) == 5
        print("  [PASS] parse_codex_events")

        # 5. Streaming stall watchdog + process group cleanup
        stall_res = run_streaming_codex(
            [
                sys.executable,
                "-u",
                "-c",
                (
                    "import json, time; "
                    "print(json.dumps({'type':'thread.started'}), flush=True); "
                    "time.sleep(30)"
                ),
            ],
            tmp,
            os.environ.copy(),
            timeout_s=10.0,
            stall_timeout_s=0.6,
        )
        assert stall_res.stalled and not stall_res.timed_out
        assert stall_res.duration_s < 4.0
        assert len(stall_res.last_events) == 1
        print(f"  [PASS] stall watchdog triggered cleanly in {stall_res.duration_s:.2f}s")

        # 6. Streaming total timeout watchdog
        timeout_res = run_streaming_codex(
            [
                sys.executable,
                "-u",
                "-c",
                (
                    "import json, time\n"
                    "for i in range(100):\n"
                    "    print(json.dumps({'type':'turn.started','i':i}), flush=True)\n"
                    "    time.sleep(0.1)\n"
                ),
            ],
            tmp,
            os.environ.copy(),
            timeout_s=0.6,
            stall_timeout_s=5.0,
        )
        assert timeout_res.timed_out and not timeout_res.stalled
        assert timeout_res.duration_s < 4.0
        print(f"  [PASS] total timeout watchdog triggered cleanly in {timeout_res.duration_s:.2f}s")

        # 7. Baseline table & JSON report output
        sample_res = [
            ScenarioResult(
                name="s_messy_monorepo",
                passed=True,
                duration_s=12.34,
                detail="ok",
                telemetry=Telemetry(mcp_calls=3, mcp_errors=0, rg_fast_path_hits=2, rg_fallbacks=1, shim_rm_rc=0, host_diff_files=0),
                baseline=BaselineResult(passed=True, duration_s=15.67, exit_code=0, detail="ok"),
            )
        ]
        table = format_baseline_table(sample_res)
        assert "s_messy_monorepo" in table and "3/0" in table and "2/1" in table
        report_file = tmp / "report.json"
        write_json_report(report_file, dummy_cfg, sample_res, 12.34)
        parsed_report = json.loads(report_file.read_text(encoding="utf-8"))
        assert parsed_report["summary"]["passed"] == 1
        assert parsed_report["scenarios"][0]["telemetry"]["mcp_calls"] == 3
        assert parsed_report["scenarios"][0]["baseline"]["duration_s"] == 15.67
        print("  [PASS] baseline table & JSON report serialization")

    print("All self-tests passed!")
    return 0


# ---------------------------------------------------------------------------
# CLI & main runner
# ---------------------------------------------------------------------------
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
            + ", ".join(spec.name for spec in SCENARIOS)
        ),
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=90.0,
        help="Per-command total timeout in seconds.",
    )
    parser.add_argument(
        "--stall-timeout",
        type=float,
        default=30.0,
        help="Inactivity stall timeout in seconds with no stdout/stderr output from `codex exec`.",
    )
    parser.add_argument(
        "--compare-baseline",
        action="store_true",
        help="Also run each selected scenario with VEPO_NO_SHIM=1 in a plain checkout and print an A/B table.",
    )
    parser.add_argument(
        "--json-report",
        default="",
        help="Write structured JSON scorecard report to this path.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate CLI arguments and print the execution plan without invoking `codex`.",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run deterministic offline unit checks for watchdogs, env isolation, and telemetry parsers.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.self_test:
        return run_self_test()

    scenario_map = {spec.name: spec for spec in SCENARIOS}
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
        selected = [scenario_map[name] for name in requested]
    else:
        selected = list(SCENARIOS)

    json_report_path = Path(args.json_report).expanduser().resolve() if args.json_report.strip() else None

    if args.dry_run:
        print("vepo Live Codex QA Suite (DRY RUN)")
        print(f"  vepo:             {Path(args.vepo).expanduser().resolve()}")
        print(f"  codex:            {args.codex or '(not found)'}")
        print(f"  model:            {args.model} (reasoning_effort={args.reasoning_effort})")
        print(f"  timeout:          {args.timeout:.1f}s (stall_timeout={args.stall_timeout:.1f}s)")
        print(f"  compare_baseline: {args.compare_baseline}")
        print(f"  json_report:      {json_report_path or '(none)'}")
        print(f"  scenarios ({len(selected)}/{len(SCENARIOS)}):")
        for spec in selected:
            print(f"    - {spec.name}")
        return 0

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

    cfg = Config(
        vepo_bin=vepo_bin,
        codex_bin=codex_bin,
        model=args.model,
        reasoning_effort=args.reasoning_effort,
        timeout_s=args.timeout,
        stall_timeout_s=args.stall_timeout,
        compare_baseline=args.compare_baseline,
        json_report=json_report_path,
    )

    print("vepo Live Codex QA Suite")
    print(f"  vepo:             {cfg.vepo_bin}")
    print(f"  codex:            {cfg.codex_bin}")
    print(f"  model:            {cfg.model} (reasoning_effort={cfg.reasoning_effort})")
    print(f"  timeouts:         total={cfg.timeout_s:.1f}s, stall={cfg.stall_timeout_s:.1f}s")
    print(f"  compare_baseline: {cfg.compare_baseline}")
    print(f"  scenarios:        {len(selected)}/{len(SCENARIOS)}")
    print()

    results: list[ScenarioResult] = []
    suite_t0 = time.perf_counter()

    with tempfile.TemporaryDirectory(prefix="vepo-codex-live-qa-") as tmp_root_str:
        tmp_root = Path(tmp_root_str)
        for spec in selected:
            sandbox_root = tmp_root / spec.name / "vepo"
            sandbox_root.mkdir(parents=True, exist_ok=True)
            print(f"==> Running {spec.name} ...", flush=True)
            t0 = time.perf_counter()
            try:
                detail, notes, tel = spec.run_fn(sandbox_root, cfg)
                dt = time.perf_counter() - t0
                res = ScenarioResult(
                    name=spec.name,
                    passed=True,
                    duration_s=dt,
                    detail=detail,
                    notes=notes,
                    telemetry=tel,
                )
            except Exception as exc:
                dt = time.perf_counter() - t0
                tel = collect_telemetry(sandbox_root, spec.name, [], host_diff_files=0)
                res = ScenarioResult(
                    name=spec.name,
                    passed=False,
                    duration_s=dt,
                    detail=str(exc),
                    telemetry=tel,
                )

            if cfg.compare_baseline:
                base_root = tmp_root / spec.name / "baseline"
                base_root.mkdir(parents=True, exist_ok=True)
                print(f"    Running baseline (VEPO_NO_SHIM=1) for {spec.name} ...", flush=True)
                try:
                    res.baseline = spec.baseline_fn(base_root, cfg)
                except Exception as exc:
                    res.baseline = BaselineResult(
                        passed=False,
                        duration_s=0.0,
                        exit_code=1,
                        detail=f"baseline exception: {exc}",
                    )

            results.append(res)

            tag = "PASS" if res.passed else "FAIL"
            print(f"  [{tag}] {res.name} ({res.duration_s:.2f}s) — {res.detail}")
            for note in res.notes:
                print(f"         • {note}")
            if res.baseline is not None:
                btag = "PASS" if res.baseline.passed else "FAIL"
                print(
                    f"         • baseline [{btag}] {res.baseline.duration_s:.2f}s "
                    f"(rc={res.baseline.exit_code}) — {res.baseline.detail}"
                )
            print(flush=True)

    total_dt = time.perf_counter() - suite_t0
    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count

    print("=" * 78)
    print(f"Summary: {passed_count}/{len(results)} passed, {failed_count} failed in {total_dt:.2f}s")
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        first_line = r.detail.splitlines()[0] if r.detail else ""
        tel = r.telemetry
        print(
            f"  [{status}] {r.name:<42} {r.duration_s:6.2f}s  "
            f"mcp={tel.mcp_calls}/{tel.mcp_errors} rg={tel.rg_fast_path_hits}/{tel.rg_fallbacks} "
            f"host_diff={tel.host_diff_files}  {first_line}"
        )
    print("=" * 78)

    if cfg.compare_baseline:
        print()
        print(format_baseline_table(results))

    if cfg.json_report is not None:
        write_json_report(cfg.json_report, cfg, results, total_dt)
        print(f"\nWrote JSON report to {cfg.json_report}")

    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
