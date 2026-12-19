#!/usr/bin/env python3
"""Benchmark bounded experiment search against ordinary subset planning.

Usage: python3 research/agent-study/search/native/control.py --vepo /path/to/vepo

All Git repositories and Vepo state live in a fresh temporary directory. The
only inherited Vepo setting is VEPO_TRACE_LOG, which remains useful for tracing.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

CHECK = """from pathlib import Path
import sys
v = {name: int(Path(name).read_text()) for name in "abcde"}
# The fifth change masks the pair. The interaction-only control ignores c,d,e.
pair = v["a"] and v["b"]
failed = pair if "pair" in sys.argv else ((pair and not v["e"]) or v["c"] or v["d"])
raise SystemExit(int(failed))
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vepo", required=True, type=Path, help="new CLI binary")
    args = parser.parse_args()
    binary = args.vepo.resolve()
    if not binary.is_file():
        parser.error(f"not a file: {binary}")

    # Do not inherit another Vepo installation's state/config; retain tracing.
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("VEPO_", "GIT_")) or k == "VEPO_TRACE_LOG"
    }
    env.update(
        GIT_AUTHOR_NAME="fixture",
        GIT_AUTHOR_EMAIL="fixture@invalid",
        GIT_COMMITTER_NAME="fixture",
        GIT_COMMITTER_EMAIL="fixture@invalid",
    )
    with tempfile.TemporaryDirectory(prefix="vepo-search-bench-") as td:
        root = Path(td)
        repo = root / "repo"
        repo.mkdir()
        env.update(
            VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "slots")
        )

        def call(*cmd: str) -> str:
            return subprocess.check_output(cmd, cwd=repo, env=env, text=True).strip()

        call("git", "init", "-q")
        for name in "abcde":
            (repo / name).write_text("0\n")
        (repo / "check.py").write_text(CHECK)
        call("git", "add", ".")
        call("git", "commit", "-qm", "fixture base")
        call(str(binary), "init")
        for name in "abcde":
            call(str(binary), "new", name)
            call(str(binary), "edit", name, name, "--replace", "0", "--with", "1")

        def experiment(
            extra: tuple[str, ...], label: str, case: str = "multi"
        ) -> tuple[dict, float]:
            start = time.monotonic()
            raw = call(
                str(binary),
                "experiment",
                "a",
                "b",
                "c",
                "d",
                "e",
                "--budget",
                "32",
                "--jobs",
                "2",
                *extra,
                "--",
                "python3",
                "-IB",
                "check.py",
                case,
            )
            elapsed = time.monotonic() - start
            report = json.loads(raw)
            (root / f"{label}.json").write_text(json.dumps(report, indent=2))
            return report, elapsed

        for flags in [("--search",), (), ("--search", "--context", "demo-v1")]:
            r, t = experiment(flags, "control")
            print(flags, r.get("planner", len(r["rows"])), t, flush=True)


main()
