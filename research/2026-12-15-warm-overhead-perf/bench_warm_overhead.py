#!/usr/bin/env python3
"""
Reproducible warm execution overhead benchmark for vepo.
Captures wall time, VEPO_SLOT_TRACE=1 phase breakdown (us), load average,
and compares one-shot (capture on/off, same/cross-delta), leased, concurrent,
and Git baselines.
"""
import argparse
import concurrent.futures
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


def percentile(vals, pct):
    if not vals:
        return None
    s = sorted(vals)
    idx = max(0, min(len(s) - 1, (len(s) * pct + 99) // 100 - 1))
    return round(s[idx], 2)


def summarize(vals):
    if not vals:
        return {"n": 0, "p50_ms": None, "p95_ms": None, "min_ms": None, "max_ms": None}
    return {
        "n": len(vals),
        "p50_ms": percentile(vals, 50),
        "p95_ms": percentile(vals, 95),
        "min_ms": round(min(vals), 2),
        "max_ms": round(max(vals), 2),
    }


def parse_phases(stderr_text):
    phases = {}
    for line in stderr_text.splitlines():
        if line.startswith("vepo-slot-phase "):
            parts = line.split()
            if len(parts) == 3:
                name = parts[1]
                us = int(parts[2])
                phases[name] = phases.get(name, 0) + us
    return phases


def run_cmd(cmd, cwd, env):
    t0 = time.perf_counter()
    with tempfile.TemporaryFile() as out_f, tempfile.TemporaryFile() as err_f:
        p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=out_f, stderr=err_f)
        _, status, ru = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(status)
        wall_ms = (time.perf_counter() - t0) * 1000.0
        out_f.seek(0)
        err_f.seek(0)
        stdout = out_f.read().decode("utf-8", errors="replace")
        stderr = err_f.read().decode("utf-8", errors="replace")
    cpu_ms = (ru.ru_utime + ru.ru_stime) * 1000.0
    rss_mb = ru.ru_maxrss / (1024.0 * 1024.0) if sys.platform == "darwin" else ru.ru_maxrss / 1024.0
    return {
        "wall_ms": wall_ms,
        "cpu_ms": round(cpu_ms, 2),
        "peak_rss_mb": round(rss_mb, 2),
        "rc": p.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "phases_us": parse_phases(stderr),
    }


def load_avg():
    try:
        return list(os.getloadavg())
    except OSError:
        return []


def summarize_samples(samples):
    walls = [s["wall_ms"] for s in samples]
    cpus = [s["cpu_ms"] for s in samples if "cpu_ms" in s]
    rss = [s["peak_rss_mb"] for s in samples if "peak_rss_mb" in s]
    phase_keys = sorted({k for s in samples for k in s.get("phases_us", {})})
    phase_summary = {}
    for k in phase_keys:
        vals_ms = [s["phases_us"].get(k, 0) / 1000.0 for s in samples]
        phase_summary[k] = summarize(vals_ms)
    return {
        "wall": summarize(walls),
        "cpu": summarize(cpus),
        "peak_rss_mb": summarize(rss),
        "failures": sum(1 for s in samples if s["rc"] != 0),
        "phases_ms": phase_summary,
    }


def setup_vepo_repo(vepo_bin, repo_dir, state_dir):
    env = dict(os.environ)
    env.update(
        VEPO_NO_SHIM="1",
        VEPO_LAZY_SLOT="0",
        VEPO_SLOT_TRACE="1",
        VEPO_SKELETON_DIR=str(state_dir / "sk.noindex"),
        VEPO_CACHE_DIR=str(state_dir / "cache"),
        VEPO_INDEX_DIR=str(state_dir / "index"),
        VEPO_DEP_CACHE_DIR=str(state_dir / "deps"),
        VEPO_EVENTS_DIR=str(state_dir / "events"),
    )
    env.pop("VEPO_TRACE_LOG", None)
    env.pop("VEPO_DELTA", None)
    env.pop("VEPO_SLOT_DIR", None)
    env.pop("VEPO_SLOT", None)
    env.pop("VEPO_TASK", None)
    r = subprocess.run([vepo_bin, "init"], cwd=repo_dir, env=env, text=True, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"vepo init failed: {r.stderr}")
    for name, marker in [("d1", "bench-d1.txt"), ("d2", "bench-d2.txt")]:
        subprocess.run([vepo_bin, "new", name], cwd=repo_dir, env=env, check=True, capture_output=True)
        subprocess.run(
            [vepo_bin, "edit", name, marker, "--stdin"],
            cwd=repo_dir,
            env=env,
            input=f"hello {name}\n",
            text=True,
            check=True,
            capture_output=True,
        )
    return env


def bench_repo(vepo_bin, repo_name, repo_src, work_root, iters=7):
    print(f"\n=== Benchmarking {repo_name} (src={repo_src}, iters={iters}) ===", flush=True)
    case_dir = work_root / repo_name
    if case_dir.exists():
        shutil.rmtree(case_dir, ignore_errors=True)
    case_dir.mkdir(parents=True)
    repo = case_dir / "repo"
    state = case_dir / "state"
    state.mkdir()

    # Copy fixture cleanly so we never mutate source
    if sys.platform == "darwin":
        subprocess.run(["cp", "-c", "-R", "-p", str(repo_src), str(repo)], check=True)
    else:
        subprocess.run(["cp", "-a", str(repo_src), str(repo)], check=True)
    shutil.rmtree(repo / ".vepo", ignore_errors=True)
    shutil.rmtree(repo / ".git/worktrees", ignore_errors=True)

    env = setup_vepo_repo(vepo_bin, repo, state)

    results = {
        "repo": repo_name,
        "load_start": load_avg(),
        "modes": {},
    }

    # Cold warmup run to warm Slot-0
    cold = run_cmd([vepo_bin, "run", "d1", "--", "true"], repo, env)
    results["cold_warmup"] = {
        "wall_ms": round(cold["wall_ms"], 2),
        "cpu_ms": cold["cpu_ms"],
        "peak_rss_mb": cold["peak_rss_mb"],
        "rc": cold["rc"],
        "phases_ms": {k: round(v / 1000.0, 2) for k, v in cold["phases_us"].items()},
    }
    print(f"  cold warmup: {cold['wall_ms']:.1f} ms (rc={cold['rc']})", flush=True)

    # 1. Warm one-shot capture ON (same Delta)
    samples = [run_cmd([vepo_bin, "run", "d1", "--", "true"], repo, env) for _ in range(iters)]
    results["modes"]["warm_oneshot_capture_on"] = summarize_samples(samples)
    print(f"  warm_oneshot_capture_on: p50={results['modes']['warm_oneshot_capture_on']['wall']['p50_ms']} ms", flush=True)

    # 2. Warm one-shot capture OFF (--no-capture, same Delta)
    samples = [run_cmd([vepo_bin, "run", "--no-capture", "d1", "--", "true"], repo, env) for _ in range(iters)]
    results["modes"]["warm_oneshot_capture_off"] = summarize_samples(samples)
    print(f"  warm_oneshot_capture_off: p50={results['modes']['warm_oneshot_capture_off']['wall']['p50_ms']} ms", flush=True)

    # 3. Warm cross-Delta reassignment (d1 <-> d2 alternating)
    samples = [
        run_cmd([vepo_bin, "run", "d2" if i % 2 == 0 else "d1", "--", "true"], repo, env)
        for i in range(iters)
    ]
    results["modes"]["warm_cross_delta"] = summarize_samples(samples)
    print(f"  warm_cross_delta: p50={results['modes']['warm_cross_delta']['wall']['p50_ms']} ms", flush=True)

    # 4. Warm leased execution (existing lease on d1)
    subprocess.run([vepo_bin, "slot", "create", "d1"], cwd=repo, env=env, check=True, capture_output=True)
    try:
        run_cmd([vepo_bin, "run", "d1", "--", "true"], repo, env)
        samples = [run_cmd([vepo_bin, "run", "d1", "--", "true"], repo, env) for _ in range(iters)]
        results["modes"]["warm_leased"] = summarize_samples(samples)
        print(f"  warm_leased: p50={results['modes']['warm_leased']['wall']['p50_ms']} ms", flush=True)
    finally:
        subprocess.run([vepo_bin, "slot", "remove", "d1"], cwd=repo, env=env, capture_output=True)

    # 5. Concurrent 4x warm capture-off runs
    def one_concurrent(idx):
        t = "d1" if idx % 2 == 0 else "d2"
        return run_cmd([vepo_bin, "run", "--no-capture", t, "--", "true"], repo, env)

    # Warm up 4 slots first so we measure warm contention, not cold clones
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(one_concurrent, range(4)))
    conc_samples = []
    for _ in range(3):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            conc_samples.extend(list(ex.map(one_concurrent, range(4))))
    results["modes"]["concurrent_4x_capture_off"] = summarize_samples(conc_samples)
    print(f"  concurrent_4x_capture_off: p50={results['modes']['concurrent_4x_capture_off']['wall']['p50_ms']} ms, p95={results['modes']['concurrent_4x_capture_off']['wall']['p95_ms']} ms", flush=True)

    # Measure disk footprint of vepo state dir (KiB)
    du_out = subprocess.check_output(["du", "-sk", str(state)], text=True).split()[0]
    results["state_disk_mb"] = round(int(du_out) / 1024.0, 2)

    # 6. Plain Git retained worktree baseline (`git status --porcelain` + `true`)
    wt = case_dir / "git-wt"
    subprocess.run(["git", "-C", str(repo), "worktree", "add", "--detach", str(wt)], check=True, capture_output=True)
    run_cmd(["git", "-C", str(wt), "status", "--porcelain"], wt, env)
    samples = [run_cmd(["sh", "-c", "git status --porcelain >/dev/null && true"], wt, env) for _ in range(iters)]
    results["modes"]["git_retained_worktree_status_and_true"] = summarize_samples(samples)
    print(f"  git_retained_worktree: p50={results['modes']['git_retained_worktree_status_and_true']['wall']['p50_ms']} ms", flush=True)
    subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)], capture_output=True)

    results["load_end"] = load_avg()
    shutil.rmtree(case_dir, ignore_errors=True)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vepo", required=True)
    ap.add_argument("--work-root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--iters", type=int, default=7)
    ap.add_argument("--repo", action="append", default=[], help="name=path")
    args = ap.parse_args()

    work_root = Path(args.work_root)
    work_root.mkdir(parents=True, exist_ok=True)
    ver = subprocess.check_output([args.vepo, "--version"], text=True).strip()
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "vepo_version": ver,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "iters": args.iters,
        "repos": [],
    }
    for spec in args.repo:
        name, path = spec.split("=", 1)
        report["repos"].append(bench_repo(args.vepo, name, Path(path), work_root, iters=args.iters))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(f"\nWrote report to {args.out}", flush=True)


if __name__ == "__main__":
    main()
