#!/usr/bin/env python3
"""Compare warm, captured directory and lease dispatch including CLI startup."""

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)

import argparse
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import tempfile
import time

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)


def measure(versions, count):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        contexts = {}
        samples = {}
        for key, binary in versions.items():
            repo = root / key
            repo.mkdir()
            env = dict(os.environ, VEPO_SKELETON_DIR=str(root / (key + "-slots")))
            for name in ["VEPO_DELTA", "VEPO_TASK", "VEPO_SLOT_DIR", "VEPO_LEASE_SOCK"]:
                env.pop(name, None)
            (repo / "package.json").write_text('{"name":"example"}')
            (repo / "yarn.lock").write_text("# fixture line for a large lockfile\n" * 30000)
            (repo / "a.js").write_text("export const one = 1;\n")
            for cmd in [["git", "init", "-q", "-b", "main"], ["git", "add", "."],
                        ["git", "-c", "user.name=bench", "-c", "user.email=bench@example.org",
                         "commit", "-qm", "fixture"], [binary, "init"], [binary, "new", "test"]]:
                subprocess.run(cmd, cwd=repo, env=env, check=True, stdout=subprocess.DEVNULL)
            contexts[key] = (binary, repo, env)
        for mode in ("directory", "lease"):
            samples[mode] = {key: [] for key in contexts}
            try:
                if mode == "lease":
                    for binary, repo, env in contexts.values():
                        subprocess.run([binary, "lease", "start", "test"], cwd=repo, env=env,
                                       stdout=subprocess.DEVNULL, check=True)
                for i in range(count + 3):
                    order = list(contexts)[::1 if i % 2 else -1]
                    for key in order:
                        binary, repo, env = contexts[key]
                        start = time.perf_counter_ns()
                        p = subprocess.run([binary, "run", "--backend", "mac-skeleton", "test", "--", "/bin/true"],
                                           cwd=repo, env=env, capture_output=True, check=True)
                        elapsed = (time.perf_counter_ns() - start) / 1e6
                        if (b"lease=slot-" in p.stderr) != (mode == "lease"):
                            raise RuntimeError(f"unexpected dispatch mode: {p.stderr!r}")
                        if i >= 3:
                            samples[mode][key].append(round(elapsed, 3))
            finally:
                if mode == "lease":
                    for binary, repo, env in contexts.values():
                        subprocess.run([binary, "lease", "end", "test"], cwd=repo, env=env,
                                       stdout=subprocess.DEVNULL, check=True)
    for modes in samples.values():
        for key, values in modes.items():
            modes[key] = {"median_ms": statistics.median(values),
                          "p95_ms": sorted(values)[math.ceil(count * .95) - 1], "samples_ms": values}
    return samples


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--count", type=int, default=50)
    args = parser.parse_args()
    samples = measure({"before": args.before.resolve(), "after": args.after.resolve()}, args.count)
    samples["load"] = bench_guard.record()
    print(json.dumps(samples, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("run_overhead", main))
