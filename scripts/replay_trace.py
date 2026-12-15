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
    --baseline-bin /Users/tyler/.local/bin/vepo \\
    --candidate-bin ./target/release/vepo
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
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
    "diff",
    "log",
    "read",
    "grep",
    "find-files",
    "conflicts",
    "stats",
    "logs",
    "history-query",
    "show",
    "tree",
    "blame",
}

READ_ONLY_CLI_SUBCOMMANDS = {
    ("assumptions", "list"),
    ("workspace", "list"),
    ("workspace", "path"),
    ("slot", "list"),
    ("slot", "status"),
    ("slot", "path"),
    ("lease", "status"),
    ("lease", "list"),
}

READ_ONLY_MCP_TOOLS = {
    "vepo_read",
    "vepo_grep",
    "vepo_find_files",
    "vepo_status",
    "vepo_diff",
    "vepo_log",
    "vepo_logs",
    "vepo_assumptions",
    "vepo_conflicts",
    "vepo_ls",
}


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


def parse_trace_file(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line_no, raw in enumerate(f, 1):
            s = raw.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            # Support legacy VEPO_RG_SHIM_LOG format ({mode, reason, ms, args}).
            if "surface" not in obj and "mode" in obj and "args" in obj:
                obj = {
                    "schema": 0,
                    "surface": "rg_shim",
                    "args": obj.get("args", []),
                    "mode": obj.get("mode", "unknown"),
                    "reason": obj.get("reason", "unknown"),
                    "duration_us": int(float(obj.get("ms", 0.0)) * 1000),
                    "env": {},
                    "_line": line_no,
                }
            else:
                obj["_line"] = line_no
            records.append(obj)
    return records


def is_readonly_cli_args(args: list[str], command: str | None) -> bool:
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
    if command in READ_ONLY_CLI_COMMANDS:
        return True
    return False


def normalize_rg_output(text: str, sort_lines: bool) -> list[str]:
    lines = text.splitlines()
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
        cand_trace = os.path.join(tmpdir, "cand-trace.jsonl")

        for rec in records:
            args = rec.get("args") or []
            cwd = workdir or slot_dir or rec.get("cwd") or os.getcwd()
            if not os.path.isdir(cwd):
                skipped += 1
                continue

            base_env = os.environ.copy()
            # Clear tracing / shim bypass vars before configuring per-side env.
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

            # Preserve recorded RIPGREP_CONFIG_PATH / VEPO_NO_* if present.
            rec_env = rec.get("env") or {}
            for k in ("RIPGREP_CONFIG_PATH", "VEPO_NO_SHIM", "VEPO_NO_RG_SHIM", "VEPO_NO_HOOKS"):
                if k in rec_env:
                    base_env[k] = str(rec_env[k])

            oracle_env = base_env.copy()
            oracle_env["VEPO_NO_SHIM"] = "1"
            oracle_env["VEPO_NO_RG_SHIM"] = "1"

            cand_env = base_env.copy()
            cand_env["VEPO_TRACE_LOG"] = cand_trace
            if slot_dir:
                cand_env["VEPO_SLOT_DIR"] = slot_dir
            if lease_sock:
                cand_env["VEPO_LEASE_SOCK"] = lease_sock

            # Remove previous single-call trace so we can inspect this call's mode/reason.
            if os.path.exists(cand_trace):
                os.unlink(cand_trace)

            try:
                o_rc, o_out, _o_err, o_ms = run_cmd([real_rg, *args], cwd, oracle_env, timeout_s)
                c_rc, c_out, c_err, c_ms = run_cmd([rg_shim_bin, *args], cwd, cand_env, timeout_s)
            except subprocess.TimeoutExpired:
                mismatched += 1
                mismatches.append(
                    {
                        "line": rec.get("_line"),
                        "args": args,
                        "cwd": cwd,
                        "reason": "timeout",
                    }
                )
                continue

            oracle_ms_list.append(o_ms)
            cand_ms_list.append(c_ms)

            cand_mode = "unknown"
            cand_reason = "unknown"
            if os.path.exists(cand_trace):
                tr = parse_trace_file(Path(cand_trace))
                if tr:
                    cand_mode = str(tr[-1].get("mode", "unknown"))
                    cand_reason = str(tr[-1].get("reason", "unknown"))
            if cand_mode == "fast_path":
                fast_path_hits += 1
            else:
                fallback_hits += 1
                fallback_reasons[cand_reason] = fallback_reasons.get(cand_reason, 0) + 1

            o_lines = normalize_rg_output(o_out, sort_lines)
            c_lines = normalize_rg_output(c_out, sort_lines)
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
        cmd_name = rec.get("command")
        if not allow_mutating and not is_readonly_cli_args(args, cmd_name):
            skipped += 1
            continue
        cwd = workdir or rec.get("cwd") or rec.get("repo_root") or os.getcwd()
        if not os.path.isdir(cwd):
            skipped += 1
            continue

        try:
            c_rc, c_out, c_err, c_ms = run_cmd([candidate_bin, *args], cwd, base_env, timeout_s)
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
                b_rc, b_out, _b_err, b_ms = run_cmd([baseline_bin, *args], cwd, base_env, timeout_s)
            except subprocess.TimeoutExpired:
                mismatched += 1
                mismatches.append({"line": rec.get("_line"), "args": args, "reason": "baseline_timeout"})
                continue
            base_ms_list.append(b_ms)
            if b_rc == c_rc:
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
                        "diff": diff_lines_preview(b_out.splitlines(), c_out.splitlines()),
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


def _mcp_session_replay(
    vepo_bin: str,
    repo_root: str,
    calls: list[tuple[str, dict[str, Any]]],
    timeout_s: float,
) -> list[tuple[bool, str, float]]:
    env = os.environ.copy()
    env.pop("VEPO_TRACE_LOG", None)
    env["VEPO_EVENTS"] = "off"
    proc = subprocess.Popen(
        [vepo_bin, "-C", repo_root, "mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="replace",
        env=env,
    )
    assert proc.stdin is not None and proc.stdout is not None
    results: list[tuple[bool, str, float]] = []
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
        _ = proc.stdout.readline()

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
            proc.stdin.write(json.dumps(req) + "\n")
            proc.stdin.flush()
            resp_line = proc.stdout.readline()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            if not resp_line:
                results.append((False, "<eof>", elapsed_ms))
                break
            resp = json.loads(resp_line)
            if resp.get("error"):
                results.append((False, json.dumps(resp["error"]), elapsed_ms))
            else:
                res_obj = resp.get("result") or {}
                is_err = bool(res_obj.get("isError", False))
                content = res_obj.get("content") or []
                text = content[0].get("text", "") if content and isinstance(content[0], dict) else ""
                results.append((not is_err, text, elapsed_ms))
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
        try:
            proc.wait(timeout=min(5.0, timeout_s))
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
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
    grouped: dict[str, list[dict[str, Any]]] = {}
    skipped = 0
    for rec in records:
        tool = str(rec.get("tool", ""))
        if not allow_mutating and tool not in READ_ONLY_MCP_TOOLS:
            skipped += 1
            continue
        repo_root = workdir or rec.get("repo_root") or rec.get("cwd") or os.getcwd()
        if not os.path.isdir(repo_root):
            skipped += 1
            continue
        grouped.setdefault(repo_root, []).append(rec)

    matched = 0
    mismatched = 0
    base_ms_list: list[float] = []
    cand_ms_list: list[float] = []
    mismatches: list[dict[str, Any]] = []

    for repo_root, recs in grouped.items():
        calls = [(str(r.get("tool", "")), r.get("arguments") or {}) for r in recs]
        cand_res = _mcp_session_replay(candidate_bin, repo_root, calls, timeout_s)
        base_res = (
            _mcp_session_replay(baseline_bin, repo_root, calls, timeout_s)
            if baseline_bin
            else None
        )
        for i, rec in enumerate(recs):
            c_ok, c_text, c_ms = cand_res[i] if i < len(cand_res) else (False, "<missing>", 0.0)
            cand_ms_list.append(c_ms)
            if base_res is not None:
                b_ok, b_text, b_ms = base_res[i] if i < len(base_res) else (False, "<missing>", 0.0)
                base_ms_list.append(b_ms)
                if c_ok == b_ok:
                    matched += 1
                else:
                    mismatched += 1
                    mismatches.append(
                        {
                            "line": rec.get("_line"),
                            "tool": rec.get("tool"),
                            "arguments": rec.get("arguments"),
                            "baseline_ok": b_ok,
                            "cand_ok": c_ok,
                            "baseline_text": b_text[:200],
                            "cand_text": c_text[:200],
                        }
                    )
            else:
                rec_ok = rec.get("ok")
                if rec_ok is None or bool(rec_ok) == c_ok:
                    matched += 1
                else:
                    mismatched += 1
                    mismatches.append(
                        {
                            "line": rec.get("_line"),
                            "tool": rec.get("tool"),
                            "arguments": rec.get("arguments"),
                            "recorded_ok": rec_ok,
                            "cand_ok": c_ok,
                            "cand_text": c_text[:200],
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
            key = json.dumps(["cli", rec.get("cwd"), rec.get("args")], sort_keys=True)
        elif surface == "mcp":
            key = json.dumps(["mcp", rec.get("repo_root"), rec.get("tool"), rec.get("arguments")], sort_keys=True)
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

    records = parse_trace_file(trace_path)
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
