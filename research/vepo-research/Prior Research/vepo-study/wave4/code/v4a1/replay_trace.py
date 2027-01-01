#!/usr/bin/env python3
"""Differential replay harness for `VEPO_TRACE_LOG` recordings.

Replays recorded `rg` shim, `vepo` CLI, and `vepo mcp` traffic against a
candidate `vepo` binary (e.g. a PR branch build) and compares behavior against
real `rg` and/or a baseline `vepo` binary.

Usage examples:
  # 1. Record real usage in your shell:
  export VEPO_TRACE_LOG="$HOME/.local/share/vepo/trace.jsonl"

  # 2. Replay recorded `rg` calls against real `rg` vs candidate `rg` shim:
  python3 scripts/replay_trace.py \\
    --trace "$HOME/.local/share/vepo/trace.jsonl" \\
    --surface rg \\
    --candidate-bin ./target/release/vepo \\
    --slot-dir /path/to/slot-0 \\
    --lease-sock /path/to/lease.sock

  # 3. Replay read-only CLI + MCP calls comparing baseline `main` vs candidate PR:
  python3 scripts/replay_trace.py \\
    --trace "$HOME/.local/share/vepo/trace.jsonl" \\
    --surface all \\
    --baseline-bin "$(which vepo)" \\
    --candidate-bin ./target/release/vepo
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import os
import selectors
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any


READ_ONLY_CLI_COMMANDS = {
    "status",
    "ls",
    "list",
    "diff",
    "log",
    "read",
    "grep",
    "conflicts",
    "stats",
    "logs",
    "history-query",
    "doctor",
    "symbols",
    "compare",
}

READ_ONLY_CLI_SUBCOMMANDS = {
    ("assumptions", "list"),
    ("workspace", "list"),
    ("workspace", "path"),
    ("slot", "ls"),
    ("slot", "path"),
    ("slot", "env"),
    ("lease", "ls"),
    ("op", "log"),
    ("fskit", "status"),
    ("fskit", "ls"),
}

ALWAYS_READ_ONLY_MCP_TOOLS = {
    "vepo_read",
    "vepo_grep",
    "vepo_find_files",
    "vepo_status",
    "vepo_diff",
    "vepo_log",
    "vepo_logs",
    "vepo_conflicts",
    "vepo_delta_list",
    "vepo_context",
    "vepo_find_symbol",
    "vepo_symbols",
}

ROUTING_ENV_KEYS = (
    "VEPO_DELTA",
    "VEPO_TASK",
    "VEPO_SLOT",
    "VEPO_SLOT_DIR",
    "VEPO_LEASE",
    "VEPO_NO_SHIM",
    "VEPO_NO_RG_SHIM",
    "VEPO_NO_HOOKS",
    "VEPO_SLOT_PREWARM",
    "RIPGREP_CONFIG_PATH",
)


def percentile(values: list[float], pct: int) -> float | None:
    if not values:
        return None
    s = sorted(values)
    idx = min(len(s) - 1, max(0, (len(s) * pct + 99) // 100 - 1))
    return s[idx]


def find_real_rg(explicit: str | None) -> str | None:
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    path_env = os.environ.get("PATH", "")
    for d in path_env.split(os.pathsep):
        if not d:
            continue
        cand = os.path.join(d, "rg")
        if not (os.path.isfile(cand) and os.access(cand, os.X_OK)):
            continue
        try:
            real = os.path.realpath(cand)
        except OSError:
            real = cand
        # Skip symlinks pointing at `vepo` multicall binary.
        if os.path.basename(real) == "vepo":
            continue
        return cand
    return None


def parse_trace_file_with_stats(path: Path) -> tuple[list[dict[str, Any]], int]:
    records: list[dict[str, Any]] = []
    malformed = 0
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, raw in enumerate(f, 1):
            s = raw.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
            except (json.JSONDecodeError, ValueError, RecursionError):
                malformed += 1
                continue
            if not isinstance(obj, dict):
                malformed += 1
                continue
            # Support legacy VEPO_RG_SHIM_LOG format ({mode, reason, ms, args}).
            if "surface" not in obj and "mode" in obj and "args" in obj:
                raw_ms = obj.get("ms", 0.0)
                try:
                    ms_val = float(raw_ms)
                except (TypeError, ValueError):
                    ms_val = 0.0
                except OverflowError:
                    malformed += 1
                    continue
                # Legacy logs used float milliseconds. Invalid numeric values
                # cannot safely become an integer duration; skip those lines.
                if raw_ms is not None and not isinstance(raw_ms, bool):
                    if ms_val < 0 or not math.isfinite(ms_val):
                        malformed += 1
                        continue
                    scaled_ms = ms_val * 1000
                    if not math.isfinite(scaled_ms):
                        malformed += 1
                        continue
                else:
                    scaled_ms = ms_val * 1000
                obj = {
                    "schema": 0,
                    "surface": "rg_shim",
                    "args": obj.get("args", []),
                    "mode": obj.get("mode", "unknown"),
                    "reason": obj.get("reason", "unknown"),
                    "duration_us": int(scaled_ms),
                    "env": {},
                    "_line": line_no,
                }
            else:
                obj["_line"] = line_no
            records.append(obj)
    return records, malformed


def parse_trace_file(path: Path) -> list[dict[str, Any]]:
    records, _ = parse_trace_file_with_stats(path)
    return records


def is_readonly_cli_args(args: list[str], _command: str | None = None) -> bool:
    # Skip leading global flags like `-C <dir>` / `--repo <dir>`.
    pos: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-C", "--repo"):
            i += 2
            continue
        if a.startswith("--repo="):
            i += 1
            continue
        if a.startswith("-"):
            i += 1
            continue
        pos.append(a)
        i += 1
        if len(pos) >= 2:
            break
    if not pos:
        return False
    first = pos[0]
    if first in READ_ONLY_CLI_COMMANDS:
        return True
    if len(pos) >= 2 and (first, pos[1]) in READ_ONLY_CLI_SUBCOMMANDS:
        return True
    return False


def is_readonly_mcp_call(tool: str, arguments: Any) -> bool:
    if isinstance(arguments, dict) and arguments.get("_truncated") is True:
        return False
    if tool in ALWAYS_READ_ONLY_MCP_TOOLS:
        return True
    if tool == "vepo_assumptions":
        return isinstance(arguments, dict) and arguments.get("action") == "list"
    return False


def has_rg_context_flags(args: list[str]) -> bool:
    for a in args:
        if a == "--":
            break
        if a in ("-A", "-B", "-C", "--context", "--before-context", "--after-context"):
            return True
        if a.startswith(("--context=", "--before-context=", "--after-context=")):
            return True
        if a.startswith("-") and not a.startswith("--") and len(a) > 1:
            for ch in a[1:]:
                if ch in ("A", "B", "C"):
                    return True
    return False


def normalize_rg_output(text: str, sort_lines: bool) -> list[str]:
    if not text:
        return []
    # Split strictly on '\n' so Unicode line separators (\u2028/\u2029) are not
    # split and trailing newline differences are preserved via the split list.
    lines = text.split("\n")
    if sort_lines:
        return sorted(lines)
    return lines


def diff_lines_preview(expected: list[str], actual: list[str], max_lines: int = 20) -> list[str]:
    diff = list(
        difflib.unified_diff(
            expected,
            actual,
            fromfile="oracle",
            tofile="candidate",
            lineterm="",
            n=1,
        )
    )
    if len(diff) > max_lines:
        return diff[:max_lines] + [f"... ({len(diff) - max_lines} more diff lines)"]
    return diff


def make_rg_symlink(candidate_bin: str, tmpdir: str) -> str:
    link_path = os.path.join(tmpdir, "rg")
    if os.path.lexists(link_path):
        os.unlink(link_path)
    os.symlink(os.path.abspath(candidate_bin), link_path)
    return link_path


def resolve_rg_cwd(rec: dict[str, Any], workdir: str | None, slot_dir: str | None) -> str:
    if workdir:
        return workdir
    rec_cwd = rec.get("cwd")
    if slot_dir:
        # Preserve subdirectory relative to recorded VEPO_SLOT_DIR if present.
        rec_slot = (rec.get("env") or {}).get("VEPO_SLOT_DIR")
        if rec_cwd and rec_slot:
            try:
                rel = os.path.relpath(rec_cwd, rec_slot)
                if rel != "." and not rel.startswith(".."):
                    remapped = os.path.join(slot_dir, rel)
                    if os.path.isdir(remapped):
                        return remapped
            except ValueError:
                pass
        return slot_dir
    return rec_cwd or os.getcwd()


def run_cmd(
    argv: list[str],
    cwd: str,
    env: dict[str, str],
    timeout_s: float = 30.0,
) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    proc = subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="replace",
        timeout=timeout_s,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return proc.returncode, proc.stdout, proc.stderr, elapsed_ms


def replay_rg_records(
    records: list[dict[str, Any]],
    *,
    candidate_bin: str,
    real_rg: str,
    workdir: str | None,
    slot_dir: str | None,
    lease_sock: str | None,
    sort_lines: bool,
    timeout_s: float,
) -> dict[str, Any]:
    matched = 0
    mismatched = 0
    skipped = 0
    fast_path_hits = 0
    fallback_hits = 0
    fallback_reasons: dict[str, int] = {}
    oracle_ms_list: list[float] = []
    cand_ms_list: list[float] = []
    mismatches: list[dict[str, Any]] = []

    with tempfile.TemporaryDirectory(prefix="vepo-replay-rg-") as tmpdir:
        rg_shim_bin = make_rg_symlink(candidate_bin, tmpdir)
        # Use lightweight VEPO_RG_SHIM_LOG (no blake3 stdout hashing) to observe
        # fast_path vs fallback without skewing candidate latency.
        cand_shim_log = os.path.join(tmpdir, "cand-rg-shim.jsonl")

        for rec in records:
            args = rec.get("args") or []
            cwd = resolve_rg_cwd(rec, workdir, slot_dir)
            if not os.path.isdir(cwd):
                skipped += 1
                continue

            base_env = os.environ.copy()
            for k in (
                "VEPO_TRACE_LOG",
                "VEPO_RG_SHIM_LOG",
                "VEPO_NO_SHIM",
                "VEPO_NO_RG_SHIM",
                "VEPO_NO_HOOKS",
                "RIPGREP_CONFIG_PATH",
                "VEPO_LEASE_SOCK",
                "VEPO_SLOT_DIR",
            ):
                base_env.pop(k, None)

            rec_env = rec.get("env") or {}
            for k in ("RIPGREP_CONFIG_PATH", "VEPO_NO_SHIM", "VEPO_NO_RG_SHIM", "VEPO_NO_HOOKS"):
                if k in rec_env:
                    base_env[k] = str(rec_env[k])

            oracle_env = base_env.copy()
            oracle_env["VEPO_NO_SHIM"] = "1"
            oracle_env["VEPO_NO_RG_SHIM"] = "1"

            cand_env = base_env.copy()
            cand_env["VEPO_RG_SHIM_LOG"] = cand_shim_log
            if slot_dir:
                cand_env["VEPO_SLOT_DIR"] = slot_dir
            if lease_sock:
                cand_env["VEPO_LEASE_SOCK"] = lease_sock

            if os.path.exists(cand_shim_log):
                os.unlink(cand_shim_log)

            try:
                o_rc, o_out, _o_err, o_ms = run_cmd([real_rg, *args], cwd, oracle_env, timeout_s)
            except subprocess.TimeoutExpired:
                mismatched += 1
                mismatches.append(
                    {"line": rec.get("_line"), "args": args, "cwd": cwd, "reason": "oracle_timeout"}
                )
                continue

            try:
                c_rc, c_out, c_err, c_ms = run_cmd([rg_shim_bin, *args], cwd, cand_env, timeout_s)
            except subprocess.TimeoutExpired:
                mismatched += 1
                mismatches.append(
                    {"line": rec.get("_line"), "args": args, "cwd": cwd, "reason": "candidate_timeout"}
                )
                continue

            oracle_ms_list.append(o_ms)
            cand_ms_list.append(c_ms)

            cand_mode = "unknown"
            cand_reason = "unknown"
            if os.path.exists(cand_shim_log):
                tr = parse_trace_file(Path(cand_shim_log))
                if tr:
                    cand_mode = str(tr[-1].get("mode", "unknown"))
                    cand_reason = str(tr[-1].get("reason", "unknown"))
            if cand_mode == "fast_path":
                fast_path_hits += 1
            else:
                fallback_hits += 1
                fallback_reasons[cand_reason] = fallback_reasons.get(cand_reason, 0) + 1

            effective_sort = sort_lines and not has_rg_context_flags(args)
            o_lines = normalize_rg_output(o_out, effective_sort)
            c_lines = normalize_rg_output(c_out, effective_sort)
            if o_rc == c_rc and o_lines == c_lines:
                matched += 1
            else:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "args": args,
                        "cwd": cwd,
                        "cand_mode": cand_mode,
                        "cand_reason": cand_reason,
                        "oracle_exit": o_rc,
                        "cand_exit": c_rc,
                        "oracle_lines": len(o_lines),
                        "cand_lines": len(c_lines),
                        "cand_stderr": c_err[:300] if c_err else "",
                        "diff": diff_lines_preview(o_lines, c_lines),
                    }
                )

    return {
        "total": len(records),
        "replayed": matched + mismatched,
        "matched": matched,
        "mismatched": mismatched,
        "skipped": skipped,
        "fast_path_hits": fast_path_hits,
        "fallback_hits": fallback_hits,
        "fallback_reasons": fallback_reasons,
        "oracle_p50_ms": percentile(oracle_ms_list, 50),
        "oracle_p95_ms": percentile(oracle_ms_list, 95),
        "candidate_p50_ms": percentile(cand_ms_list, 50),
        "candidate_p95_ms": percentile(cand_ms_list, 95),
        "mismatches": mismatches,
    }


def apply_recorded_routing_env(base_env: dict[str, str], rec_env: dict[str, Any] | None) -> dict[str, str]:
    env = base_env.copy()
    for k in ROUTING_ENV_KEYS:
        env.pop(k, None)
    if rec_env:
        for k in ROUTING_ENV_KEYS:
            if k in rec_env and rec_env[k] is not None:
                env[k] = str(rec_env[k])
    return env


def replay_cli_records(
    records: list[dict[str, Any]],
    *,
    candidate_bin: str,
    baseline_bin: str | None,
    workdir: str | None,
    allow_mutating: bool,
    timeout_s: float,
) -> dict[str, Any]:
    matched = 0
    mismatched = 0
    skipped = 0
    base_ms_list: list[float] = []
    cand_ms_list: list[float] = []
    mismatches: list[dict[str, Any]] = []

    base_env = os.environ.copy()
    base_env.pop("VEPO_TRACE_LOG", None)
    base_env["VEPO_EVENTS"] = "off"

    for rec in records:
        args = rec.get("args") or []
        if not allow_mutating and not is_readonly_cli_args(args, rec.get("command")):
            skipped += 1
            continue
        cwd = workdir or rec.get("cwd") or rec.get("repo_root") or os.getcwd()
        if not os.path.isdir(cwd):
            skipped += 1
            continue

        call_env = apply_recorded_routing_env(base_env, rec.get("env"))

        try:
            c_rc, c_out, c_err, c_ms = run_cmd([candidate_bin, *args], cwd, call_env, timeout_s)
        except subprocess.TimeoutExpired:
            mismatched += 1
            mismatches.append({"line": rec.get("_line"), "args": args, "reason": "candidate_timeout"})
            continue
        cand_ms_list.append(c_ms)

        if "--json" in args and c_rc == 0:
            try:
                json.loads(c_out)
            except json.JSONDecodeError as e:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "args": args,
                        "reason": f"invalid_json: {e}",
                        "cand_stdout": c_out[:300],
                    }
                )
                continue

        if baseline_bin:
            try:
                b_rc, b_out, _b_err, b_ms = run_cmd([baseline_bin, *args], cwd, call_env, timeout_s)
            except subprocess.TimeoutExpired:
                mismatched += 1
                mismatches.append({"line": rec.get("_line"), "args": args, "reason": "baseline_timeout"})
                continue
            base_ms_list.append(b_ms)
            if b_rc == c_rc and b_out == c_out:
                matched += 1
            else:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "args": args,
                        "cwd": cwd,
                        "baseline_exit": b_rc,
                        "cand_exit": c_rc,
                        "cand_stderr": c_err[:300],
                        "diff": diff_lines_preview(b_out.split("\n"), c_out.split("\n")),
                    }
                )
        else:
            rec_rc = rec.get("exit_code")
            if rec_rc is None or rec_rc == c_rc:
                matched += 1
            else:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "args": args,
                        "cwd": cwd,
                        "recorded_exit": rec_rc,
                        "cand_exit": c_rc,
                        "cand_stderr": c_err[:300],
                    }
                )

    return {
        "total": len(records),
        "replayed": matched + mismatched,
        "matched": matched,
        "mismatched": mismatched,
        "skipped": skipped,
        "baseline_p50_ms": percentile(base_ms_list, 50),
        "baseline_p95_ms": percentile(base_ms_list, 95),
        "candidate_p50_ms": percentile(cand_ms_list, 50),
        "candidate_p95_ms": percentile(cand_ms_list, 95),
        "mismatches": mismatches,
    }


def _readline_with_timeout(stream: Any, timeout_s: float) -> str | None:
    """Read a single line from a subprocess stdout pipe with a wall-clock timeout.

    Returns `None` on timeout, `""` on EOF, or the line string.
    """
    sel = selectors.DefaultSelector()
    sel.register(stream, selectors.EVENT_READ)
    try:
        events = sel.select(timeout=timeout_s)
        if not events:
            return None
        return stream.readline()
    finally:
        sel.close()


def _mcp_session_replay(
    vepo_bin: str,
    repo_root: str,
    calls: list[tuple[str, dict[str, Any]]],
    env_overrides: dict[str, str],
    timeout_s: float,
) -> list[dict[str, Any]]:
    env = apply_recorded_routing_env(os.environ.copy(), env_overrides)
    env.pop("VEPO_TRACE_LOG", None)
    env["VEPO_EVENTS"] = "off"

    with tempfile.TemporaryFile(mode="w+t", encoding="utf-8", errors="replace") as stderr_file:
        proc = subprocess.Popen(
            [vepo_bin, "-C", repo_root, "mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=stderr_file,
            text=True,
            errors="replace",
            bufsize=1,
            env=env,
        )
        assert proc.stdin is not None and proc.stdout is not None
        results: list[dict[str, Any]] = []
        try:
            init_req = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "replay_trace", "version": "0.1"},
                },
            }
            proc.stdin.write(json.dumps(init_req) + "\n")
            proc.stdin.flush()
            init_line = _readline_with_timeout(proc.stdout, timeout_s)
            if init_line is None or init_line == "":
                reason = "init_timeout" if init_line is None else "init_eof"
                for _ in calls:
                    results.append({"ok": False, "transport_error": reason, "text": "", "ms": 0.0})
                return results

            req_id = 2
            for tool, arguments in calls:
                req = {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "method": "tools/call",
                    "params": {"name": tool, "arguments": arguments},
                }
                req_id += 1
                t0 = time.perf_counter()
                try:
                    proc.stdin.write(json.dumps(req) + "\n")
                    proc.stdin.flush()
                except BrokenPipeError:
                    results.append(
                        {"ok": False, "transport_error": "broken_pipe", "text": "", "ms": 0.0}
                    )
                    break
                resp_line = _readline_with_timeout(proc.stdout, timeout_s)
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                if resp_line is None:
                    results.append(
                        {"ok": False, "transport_error": "timeout", "text": "", "ms": elapsed_ms}
                    )
                    break
                if resp_line == "":
                    results.append(
                        {"ok": False, "transport_error": "eof", "text": "", "ms": elapsed_ms}
                    )
                    break
                try:
                    resp = json.loads(resp_line)
                except json.JSONDecodeError as e:
                    results.append(
                        {
                            "ok": False,
                            "transport_error": f"invalid_json_rpc: {e}",
                            "text": resp_line[:200],
                            "ms": elapsed_ms,
                        }
                    )
                    continue
                if resp.get("error"):
                    results.append(
                        {
                            "ok": False,
                            "transport_error": None,
                            "text": json.dumps(resp["error"]),
                            "ms": elapsed_ms,
                        }
                    )
                else:
                    res_obj = resp.get("result") or {}
                    is_err = bool(res_obj.get("isError", False))
                    content = res_obj.get("content") or []
                    text = (
                        content[0].get("text", "")
                        if content and isinstance(content[0], dict)
                        else ""
                    )
                    results.append(
                        {
                            "ok": not is_err,
                            "transport_error": None,
                            "text": text,
                            "ms": elapsed_ms,
                        }
                    )
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass
            try:
                proc.stdout.close()
            except OSError:
                pass
            try:
                proc.wait(timeout=min(5.0, timeout_s))
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            while len(results) < len(calls):
                results.append(
                    {"ok": False, "transport_error": "session_aborted", "text": "", "ms": 0.0}
                )
    return results


def replay_mcp_records(
    records: list[dict[str, Any]],
    *,
    candidate_bin: str,
    baseline_bin: str | None,
    workdir: str | None,
    allow_mutating: bool,
    timeout_s: float,
) -> dict[str, Any]:
    grouped: dict[tuple[str, tuple[tuple[str, str], ...]], list[dict[str, Any]]] = {}
    skipped = 0
    for rec in records:
        tool = str(rec.get("tool", ""))
        arguments = rec.get("arguments") or {}
        if not allow_mutating and not is_readonly_mcp_call(tool, arguments):
            skipped += 1
            continue
        if isinstance(arguments, dict) and arguments.get("_truncated") is True:
            skipped += 1
            continue
        repo_root = workdir or rec.get("repo_root") or rec.get("cwd") or os.getcwd()
        if not os.path.isdir(repo_root):
            skipped += 1
            continue
        rec_env = rec.get("env") or {}
        env_key = tuple(
            sorted((k, str(rec_env[k])) for k in ROUTING_ENV_KEYS if k in rec_env and rec_env[k] is not None)
        )
        grouped.setdefault((repo_root, env_key), []).append(rec)

    matched = 0
    mismatched = 0
    base_ms_list: list[float] = []
    cand_ms_list: list[float] = []
    mismatches: list[dict[str, Any]] = []

    for (repo_root, env_key), recs in grouped.items():
        env_dict = dict(env_key)
        calls = [(str(r.get("tool", "")), r.get("arguments") or {}) for r in recs]
        cand_res = _mcp_session_replay(candidate_bin, repo_root, calls, env_dict, timeout_s)
        base_res = (
            _mcp_session_replay(baseline_bin, repo_root, calls, env_dict, timeout_s)
            if baseline_bin
            else None
        )
        for i, rec in enumerate(recs):
            c = cand_res[i]
            cand_ms_list.append(c["ms"])
            if c["transport_error"] is not None:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "tool": rec.get("tool"),
                        "arguments": rec.get("arguments"),
                        "reason": f"candidate_{c['transport_error']}",
                        "cand_text": c["text"][:200],
                    }
                )
                continue

            if base_res is not None:
                b = base_res[i]
                base_ms_list.append(b["ms"])
                if b["transport_error"] is not None:
                    mismatched += 1
                    mismatches.append(
                        {
                            "line": rec.get("_line"),
                            "tool": rec.get("tool"),
                            "arguments": rec.get("arguments"),
                            "reason": f"baseline_{b['transport_error']}",
                        }
                    )
                    continue
                if c["ok"] == b["ok"] and c["text"] == b["text"]:
                    matched += 1
                else:
                    mismatched += 1
                    mismatches.append(
                        {
                            "line": rec.get("_line"),
                            "tool": rec.get("tool"),
                            "arguments": rec.get("arguments"),
                            "baseline_ok": b["ok"],
                            "cand_ok": c["ok"],
                            "diff": diff_lines_preview(
                                b["text"].split("\n"), c["text"].split("\n")
                            ),
                        }
                    )
            else:
                rec_ok = rec.get("ok")
                if rec_ok is None or bool(rec_ok) == c["ok"]:
                    matched += 1
                else:
                    mismatched += 1
                    mismatches.append(
                        {
                            "line": rec.get("_line"),
                            "tool": rec.get("tool"),
                            "arguments": rec.get("arguments"),
                            "recorded_ok": rec_ok,
                            "cand_ok": c["ok"],
                            "cand_text": c["text"][:200],
                        }
                    )

    return {
        "total": len(records),
        "replayed": matched + mismatched,
        "matched": matched,
        "mismatched": mismatched,
        "skipped": skipped,
        "baseline_p50_ms": percentile(base_ms_list, 50),
        "baseline_p95_ms": percentile(base_ms_list, 95),
        "candidate_p50_ms": percentile(cand_ms_list, 50),
        "candidate_p95_ms": percentile(cand_ms_list, 95),
        "mismatches": mismatches,
    }


def dedupe_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for rec in records:
        surface = rec.get("surface")
        if surface == "rg_shim":
            key = json.dumps(["rg", rec.get("cwd"), rec.get("args"), rec.get("env")], sort_keys=True)
        elif surface == "cli":
            key = json.dumps(["cli", rec.get("cwd"), rec.get("args"), rec.get("env")], sort_keys=True)
        elif surface == "mcp":
            key = json.dumps(
                ["mcp", rec.get("repo_root"), rec.get("tool"), rec.get("arguments"), rec.get("env")],
                sort_keys=True,
            )
        else:
            continue
        if key in seen:
            continue
        seen.add(key)
        out.append(rec)
    return out


def fmt_ms(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.1f}ms"


def print_human_report(report: dict[str, Any]) -> None:
    print(f"vepo trace replay: {report['trace']}")
    print(f"  candidate: {report['candidate_bin']}")
    if report.get("baseline_bin"):
        print(f"  baseline:  {report['baseline_bin']}")
    if report.get("real_rg"):
        print(f"  real rg:   {report['real_rg']}")
    if report.get("malformed_lines", 0) > 0:
        print(f"  warning:   {report['malformed_lines']} malformed trace line(s) skipped")
    print()

    if "rg_shim" in report:
        r = report["rg_shim"]
        print(
            f"[rg_shim] replayed={r['replayed']}/{r['total']} "
            f"matched={r['matched']} mismatched={r['mismatched']} skipped={r['skipped']}"
        )
        print(
            f"  fast_path={r['fast_path_hits']} fallback={r['fallback_hits']} "
            f"reasons={r['fallback_reasons']}"
        )
        print(
            f"  oracle:    p50={fmt_ms(r['oracle_p50_ms'])}  p95={fmt_ms(r['oracle_p95_ms'])}"
        )
        print(
            f"  candidate: p50={fmt_ms(r['candidate_p50_ms'])}  p95={fmt_ms(r['candidate_p95_ms'])}"
        )
        for m in r["mismatches"][:10]:
            print(f"  MISMATCH line={m.get('line')} args={m.get('args')}:")
            if "oracle_exit" in m:
                print(
                    f"    exit oracle={m['oracle_exit']} cand={m['cand_exit']} | "
                    f"lines oracle={m['oracle_lines']} cand={m['cand_lines']} | "
                    f"mode={m.get('cand_mode')} ({m.get('cand_reason')})"
                )
            else:
                print(f"    reason={m.get('reason')}")
            for dl in m.get("diff", [])[:10]:
                print(f"    {dl}")
        print()

    if "cli" in report:
        c = report["cli"]
        print(
            f"[cli] replayed={c['replayed']}/{c['total']} "
            f"matched={c['matched']} mismatched={c['mismatched']} skipped={c['skipped']}"
        )
        print(
            f"  candidate: p50={fmt_ms(c['candidate_p50_ms'])}  p95={fmt_ms(c['candidate_p95_ms'])}"
        )
        if c["baseline_p50_ms"] is not None:
            print(
                f"  baseline:  p50={fmt_ms(c['baseline_p50_ms'])}  p95={fmt_ms(c['baseline_p95_ms'])}"
            )
        for m in c["mismatches"][:10]:
            print(f"  MISMATCH line={m.get('line')} args={m.get('args')}: {m}")
        print()

    if "mcp" in report:
        m = report["mcp"]
        print(
            f"[mcp] replayed={m['replayed']}/{m['total']} "
            f"matched={m['matched']} mismatched={m['mismatched']} skipped={m['skipped']}"
        )
        print(
            f"  candidate: p50={fmt_ms(m['candidate_p50_ms'])}  p95={fmt_ms(m['candidate_p95_ms'])}"
        )
        if m["baseline_p50_ms"] is not None:
            print(
                f"  baseline:  p50={fmt_ms(m['baseline_p50_ms'])}  p95={fmt_ms(m['baseline_p95_ms'])}"
            )
        for mm in m["mismatches"][:10]:
            print(f"  MISMATCH line={mm.get('line')} tool={mm.get('tool')}: {mm}")
        print()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Differential replay harness for VEPO_TRACE_LOG.")
    ap.add_argument("--trace", required=True, help="Path to VEPO_TRACE_LOG (or VEPO_RG_SHIM_LOG) JSONL")
    ap.add_argument(
        "--surface",
        choices=("all", "rg", "cli", "mcp"),
        default="all",
        help="Which recorded surface(s) to replay (default: all)",
    )
    ap.add_argument(
        "--candidate-bin",
        default=shutil.which("vepo") or "./target/release/vepo",
        help="Path to candidate `vepo` binary under test",
    )
    ap.add_argument(
        "--baseline-bin",
        default=None,
        help="Optional baseline `vepo` binary for CLI/MCP differential comparison",
    )
    ap.add_argument("--real-rg", default=None, help="Path to real `rg` binary (auto-detected if omitted)")
    ap.add_argument("--workdir", default=None, help="Override working directory / repo root for replayed calls")
    ap.add_argument("--slot-dir", default=None, help="Set VEPO_SLOT_DIR for candidate `rg` shim replay")
    ap.add_argument("--lease-sock", default=None, help="Set VEPO_LEASE_SOCK for candidate `rg` shim replay")
    ap.add_argument("--dedupe", action="store_true", help="Deduplicate identical recorded invocations")
    ap.add_argument("--limit", type=int, default=0, help="Max records per surface (0 = unlimited)")
    ap.add_argument(
        "--no-sort-lines",
        action="store_true",
        help="Compare `rg` output line order strictly instead of sorting lines",
    )
    ap.add_argument(
        "--allow-mutating",
        action="store_true",
        help="Also replay mutating CLI/MCP calls (only use with an isolated --workdir!)",
    )
    ap.add_argument("--timeout", type=float, default=30.0, help="Per-command timeout in seconds")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args(argv)

    trace_path = Path(args.trace)
    if not trace_path.is_file():
        print(f"error: trace file not found: {trace_path}", file=sys.stderr)
        return 2
    if not os.path.isfile(args.candidate_bin):
        print(f"error: candidate binary not found: {args.candidate_bin}", file=sys.stderr)
        return 2

    records, malformed_lines = parse_trace_file_with_stats(trace_path)
    if args.dedupe:
        records = dedupe_records(records)

    rg_recs = [r for r in records if r.get("surface") == "rg_shim"]
    cli_recs = [r for r in records if r.get("surface") == "cli"]
    mcp_recs = [r for r in records if r.get("surface") == "mcp"]
    if args.limit > 0:
        rg_recs = rg_recs[: args.limit]
        cli_recs = cli_recs[: args.limit]
        mcp_recs = mcp_recs[: args.limit]

    real_rg = find_real_rg(args.real_rg)
    report: dict[str, Any] = {
        "trace": str(trace_path),
        "candidate_bin": os.path.abspath(args.candidate_bin),
        "baseline_bin": os.path.abspath(args.baseline_bin) if args.baseline_bin else None,
        "real_rg": real_rg,
        "malformed_lines": malformed_lines,
    }

    total_mismatches = 0

    if args.surface in ("all", "rg") and rg_recs:
        if not real_rg:
            print("error: could not find real `rg` binary in PATH (pass --real-rg)", file=sys.stderr)
            return 2
        rg_res = replay_rg_records(
            rg_recs,
            candidate_bin=args.candidate_bin,
            real_rg=real_rg,
            workdir=args.workdir,
            slot_dir=args.slot_dir,
            lease_sock=args.lease_sock,
            sort_lines=not args.no_sort_lines,
            timeout_s=args.timeout,
        )
        report["rg_shim"] = rg_res
        total_mismatches += rg_res["mismatched"]

    if args.surface in ("all", "cli") and cli_recs:
        cli_res = replay_cli_records(
            cli_recs,
            candidate_bin=args.candidate_bin,
            baseline_bin=args.baseline_bin,
            workdir=args.workdir,
            allow_mutating=args.allow_mutating,
            timeout_s=args.timeout,
        )
        report["cli"] = cli_res
        total_mismatches += cli_res["mismatched"]

    if args.surface in ("all", "mcp") and mcp_recs:
        mcp_res = replay_mcp_records(
            mcp_recs,
            candidate_bin=args.candidate_bin,
            baseline_bin=args.baseline_bin,
            workdir=args.workdir,
            allow_mutating=args.allow_mutating,
            timeout_s=args.timeout,
        )
        report["mcp"] = mcp_res
        total_mismatches += mcp_res["mismatched"]

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)

    return 1 if total_mismatches > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
