#!/usr/bin/env python3
"""Replay frozen Vepo syntax stream requests and verify each without streaming."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def canonical_hash(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def run_json(args: list[str], payload: bytes | None = None) -> object:
    proc = subprocess.run(args, input=payload, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        # syntax --json may return status 1 when it successfully reports a parse error.
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"command returned invalid JSON: {args!r}\n"
            f"stdout: {proc.stdout.decode(errors='replace')}\n"
            f"stderr: {proc.stderr.decode(errors='replace')}"
        ) from exc


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: replay.py <vepo-binary> <trace.json>", file=sys.stderr)
        return 2
    binary = str(Path(sys.argv[1]).resolve())
    trace_path = Path(sys.argv[2])
    trace = json.loads(trace_path.read_text())
    requests = trace["requests"]
    lines = [json.dumps({"deltas": row["deltas"], "paths": row["paths"]}, separators=(",", ":")) for row in requests]
    stream = subprocess.run(
        [binary, "syntax", "--stream"],
        input=("\n".join(lines) + "\n").encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if stream.returncode:
        raise RuntimeError(
            f"stream failed ({stream.returncode})\nstdout: {stream.stdout.decode(errors='replace')}\n"
            f"stderr: {stream.stderr.decode(errors='replace')}"
        )
    responses = [json.loads(line) for line in stream.stdout.splitlines()]
    if len(responses) != len(requests):
        raise RuntimeError(f"expected {len(requests)} stream responses, got {len(responses)}")

    for row, response in zip(requests, responses, strict=True):
        if "report" not in response:
            raise RuntimeError(f"{row['label']}: stream request rejected: {response}")
        independent_results = []
        for delta_id in row["deltas"]:
            independent = run_json(
                [binary, "syntax", "--delta", delta_id, "--json", *row["paths"]]
            )
            if not isinstance(independent, dict) or "results" not in independent:
                raise RuntimeError(f"{row['label']}: malformed independent report: {independent}")
            independent_results.extend(independent["results"])
        report = response["report"]
        parity = independent_results == report["results"]
        statuses = [result.get("status", "unknown") for result in report["results"]]
        independent_statuses = [result.get("status", "unknown") for result in independent_results]
        if not parity or statuses != independent_statuses:
            raise RuntimeError(
                f"{row['label']}: streamed report differs from independent checks"
            )
        record = {
            "label": row["label"],
            "deltas": row["deltas"],
            "paths": row["paths"],
            "report_sha256": canonical_hash(report),
            "parses": response["parses"],
            "pools_created": response["pools_created"],
            "independent_status_checks": {
                "passed": True,
                "targets_checked": len(row["deltas"]),
                "stream_statuses": statuses,
                "independent_statuses": independent_statuses,
            },
        }
        print(json.dumps(record, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError, RuntimeError) as exc:
        print(f"replay.py: {exc}", file=sys.stderr)
        raise SystemExit(1)
