#!/usr/bin/env python3
"""Measure CLI latency and concurrent checkout throughput in temporary Git repos."""

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import tempfile
from time import perf_counter

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)


def measure(command, cwd, env, content=None):
    start = perf_counter()
    result = subprocess.run(
        command, cwd=cwd, env=env, input=content, text=True,
        capture_output=True, timeout=180,
    )
    if result.returncode and not (len(command) >= 2 and command[1] == "grep" and result.returncode == 1):
        raise RuntimeError(f"{command} exited {result.returncode}: {result.stderr.strip()}")
    return (perf_counter() - start) * 1000, result.stdout


def fixture(root, size, widths, repeats, binary):
    repo = root / str(size)
    repo.mkdir()
    env = dict(os.environ, VEPO_SKELETON_DIR=str(root / "slots"))

    def call(*args, content=None):
        return measure([binary, *args], repo, env, content)

    def git(*args):
        return measure(["git", *args], repo, env)

    for i in range(size):
        path = repo / f"pkg{i // 100:04}" / f"m{i:06}.txt"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"module {i}\n", encoding="utf-8")
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Bench", "-c", "user.email=bench@example.org",
        "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
    call("init")
    call("new", "seed")
    for i in range(max(widths)):
        ref = f"agent-{i}"
        call("fork", "seed", ref)
        call("edit", ref, "marker.txt", "--stdin", content=f"{ref}\n")

    def run_agent(i):
        ref = f"agent-{i}"
        latency, out = call("run", ref, "--no-capture", "--", "cat", "marker.txt")
        if out.strip() != ref:
            raise ValueError(f"Expected {ref}, received {out!r}")
        return latency

    def wave(width, worker):
        with ThreadPoolExecutor(max_workers=width) as pool:
            start = perf_counter()
            individual = list(pool.map(worker, range(width)))
            elapsed = (perf_counter() - start) * 1000
        return {"wall_ms": round(elapsed, 2), "individual_ms": [round(t, 2) for t in individual]}

    first = "pkg0000/m000000.txt"
    metrics = {}
    for label, command, expected in [
        ("read", ("read", "seed", first), "module 0"),
        ("grep_first", ("grep", "seed", "module 0$", "--max", "1"), "module 0"),
        ("grep_scoped", ("grep", "seed", "absent", first), ""),
        ("grep_miss", ("grep", "seed", "absent"), ""),
    ]:
        samples = []
        for _ in range(repeats):
            latency, out = call(*command)
            matches_expected = expected in out if expected else not out.strip()
            if not matches_expected:
                raise ValueError(f"Unexpected {label} output: {out!r}")
            samples.append(round(latency, 2))
        metrics[label] = samples
    groups = []
    for width in widths:
        # Growing fan-out can require additional cold slots. Preserve that first wave separately.
        first_wave = wave(width, run_agent)
        warm = [wave(width, run_agent) for _ in range(repeats)]
        groups.append({"agents": width, "first": first_wave, "repeat": warm,
                       "median_repeat_wall_ms": median(w["wall_ms"] for w in warm)})
    worktrees = []
    setup_ms = []
    for i in range(max(widths)):
        tree = root / f"wt-{size}-{i}"
        latency, _ = git("worktree", "add", "-q", "--detach", str(tree), "HEAD")
        (tree / "marker.txt").write_text(f"agent-{i}\n", encoding="utf-8")
        worktrees.append(tree)
        setup_ms.append(round(latency, 2))

    def read_worktree(i):
        latency, out = measure(["cat", "marker.txt"], worktrees[i], env)
        if out.strip() != f"agent-{i}":
            raise ValueError(f"Unexpected worktree {i} content: {out!r}")
        return latency

    for group in groups:
        native = [wave(group["agents"], read_worktree) for _ in range(repeats)]
        group["median_ready_worktree_wall_ms"] = median(w["wall_ms"] for w in native)
    return {"tracked_files": size, "direct_ms": metrics, "concurrent_runs": groups,
            "worktree_setup_ms": setup_ms}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(__file__).resolve().parents[1] / "target/release/vepo"
    parser.add_argument("--binary", type=Path, default=default)
    parser.add_argument("--sizes", type=int, nargs="+", default=[100, 1000, 5000])
    parser.add_argument("--widths", type=int, nargs="+", default=[1, 4, 8])
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if min(*args.sizes, *args.widths, args.repeats) < 1 or len(set(args.sizes)) != len(args.sizes):
        parser.error("Use positive values and distinct fixture sizes")
    with tempfile.TemporaryDirectory(prefix="vepo-parallel-") as tmp:
        results = [fixture(Path(tmp), size, args.widths, args.repeats, args.binary.resolve())
                   for size in args.sizes]
    print(json.dumps({"platform": platform.platform(), "results": results, "load": bench_guard.record()}, indent=2))


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("bench_parallel", main, own_load=8))
