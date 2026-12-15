#!/usr/bin/env python3
"""End-to-end multi-agent workflow benchmark.

Up to sixteen simulated agents work concurrently on independent tasks in one real repository
(vuejs/core): each one opens a workspace, searches for its target, edits it, and runs the
relevant tests. Then the work is integrated: every change is combined, the full test suite runs
on the combined tree, and the result lands on `main`.

The same tasks run through three workflows:

* **git worktree**: one worktree per agent, `pnpm install --offline` in each, branches merged
  into the main checkout one by one, then the full suite.
* **Worktrunk**: `wt switch --create` + `wt step copy-ignored` per agent, then the same merges.
* **vepo**: one Delta per agent (`vepo grep` / `vepo edit` without a checkout), tests in a
  `vepo slot`, then `vepo queue --land` (compose, test the combined tree, land).

Measured per run: total wall time, per-phase wall time, peak resident memory of every process
involved (including detached vepo lease daemons), growth in used disk space on the volume
(physical, so copy-on-write sharing counts once; noisy if other processes write to the same
volume), and correctness (all requested edits on `main`, final suite passing, clean checkout).

Usage:
  python3 scripts/agent_e2e_bench.py --vepo target/release/vepo --runs 3 --out e2e-results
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
import shutil
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import git_workflow_bench as gwb  # noqa: E402
import bench_guard  # noqa: E402

SOURCE_TASKS = [
    # (file, anchor line that opens a function body, search symbol, spec)
    ("packages/shared/src/looseEqual.ts", "export function looseIndexOf(arr: any[], val: any): number {\n", "looseIndexOf", "looseEqual.spec.ts"),
    ("packages/shared/src/normalizeProp.ts", "export function parseStringStyle(cssText: string): NormalizedStyle {\n", "parseStringStyle", "normalizeProp.spec.ts"),
    ("packages/shared/src/normalizeProp.ts", "export function normalizeClass(value: unknown): string {\n", "normalizeClass", "normalizeProp.spec.ts"),
    ("packages/shared/src/escapeHtml.ts", "export function escapeHtml(string: unknown): string {\n", "escapeHtml", "escapeHtml.spec.ts"),
    ("packages/shared/src/toDisplayString.ts", "export const toDisplayString = (val: unknown): string => {\n", "toDisplayString", "toDisplayString.spec.ts"),
    ("packages/shared/src/codeframe.ts", "): string {\n", "generateCodeFrame", "codeframe.spec.ts"),
    ("packages/shared/src/general.ts", "export const remove = <T>(arr: T[], el: T): void => {\n", "remove", "general.spec.ts"),
    ("packages/shared/src/general.ts", "export const invokeArrayFns = (fns: Function[], ...arg: any[]): void => {\n", "invokeArrayFns", "general.spec.ts"),
]
# Regression tests exercise a second kind of real edit. Use separate suites
# in normalizeProp.spec.ts to expose accidental whole-file replacement.
CASES = [
    ("cssVars", "utils/cssVars", "normalizeCssVarValue", "normalizeCssVarValue(-42)).toBe('-42')"),
    ("escapeHtml", "escapeHtml", "escapeHtml", "escapeHtml('a<b&c')).toBe('a&lt;b&amp;c')"),
    ("general", "cached string functions", "camelize", "camelize('vepo-slot-id')).toBe('vepoSlotId')"),
    ("looseEqual", "utils/looseEqual", "looseEqual", "looseEqual([1, 2], ['1', '2'])).toBe(true)"),
    ("normalizeProp", "normalizeClass", "normalizeClass", "normalizeClass(['a', { b: true, c: false }])).toBe('a b')"),
    ("normalizeProp", "normalizeStyle", "normalizeStyle", "normalizeStyle([{ top: '2px' }, { top: '3px' }])).toEqual({ top: '3px' })"),
    ("toDisplayString", "toDisplayString", "toDisplayString", "toDisplayString(12345)).toBe('12345')"),
    ("codeframe", "compiler: codeframe", "generateCodeFrame", "generateCodeFrame('abc', 0, 1)).toContain('^')"),
]
TEST_TASKS = [
    (f"packages/shared/__tests__/{file}.spec.ts", f"describe('{suite}', () => {{\n", symbol, f"{file}.spec.ts")
    for file, suite, symbol, _ in CASES
]
TASKS = SOURCE_TASKS + TEST_TASKS
VITEST = "node_modules/.bin/vitest"
# Eight concurrent test runs load the machine; a generous per-test timeout keeps slow-but-correct
# runs from failing (the same timeout applies to every workflow).
TIMEOUT = "--testTimeout=60000"
FINAL_TEST = [VITEST, "run", "packages/shared", "--reporter=dot", TIMEOUT]


def edited(anchor: str, i: int) -> str:
    if i >= len(SOURCE_TASKS):
        _, _, symbol, check = CASES[i - len(SOURCE_TASKS)]
        return anchor + f"  test('{symbol} regression {i}', () => {{\n    expect({check}\n  }})\n"
    return anchor + f"  // agent {i}: reviewed\n"


def spec_cmd(spec: str) -> list[str]:
    return [VITEST, "run", f"packages/shared/__tests__/{spec}", "--reporter=dot", TIMEOUT]


class PeakRss:
    """Sample the summed RSS of this process's descendants plus detached vepo lease daemons
    working under `work`."""

    def __init__(self, work: Path):
        self.work = str(work)
        self.peak_kb = 0
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)

    def _sample(self) -> int:
        out = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,rss=,command="], capture_output=True, text=True).stdout
        procs = {}
        for line in out.splitlines():
            parts = line.split(None, 3)
            if len(parts) < 3:
                continue
            pid, ppid, rss = int(parts[0]), int(parts[1]), int(parts[2])
            procs[pid] = (ppid, rss, parts[3] if len(parts) > 3 else "")
        me = os.getpid()
        total = 0
        for pid, (ppid, rss, cmd) in procs.items():
            if pid == me:
                continue
            p, seen = pid, 0
            desc = False
            while p in procs and seen < 64:
                if procs[p][0] == me:
                    desc = True
                    break
                p, seen = procs[p][0], seen + 1
            if desc or ("lease start" in cmd and self.work in cmd):
                total += rss
        return total

    def _run(self):
        while not self._stop.is_set():
            try:
                self.peak_kb = max(self.peak_kb, self._sample())
            except Exception:  # noqa: BLE001
                pass
            time.sleep(0.1)

    def __enter__(self):
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join()


def run(argv, cwd, env, check=True):
    p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, argv))} (cwd={cwd}) rc={p.returncode}\n{p.stdout[-800:]}\n{p.stderr[-800:]}")
    return p


def apply_edit(root: Path, path: str, anchor: str, i: int):
    f = root / path
    text = f.read_text()
    assert text.count(anchor) == 1, (path, anchor)
    f.write_text(text.replace(anchor, edited(anchor, i)))


def verify_main(repo: Path, env) -> str | None:
    for i, (path, anchor, _, _) in enumerate(TASKS):
        if edited(anchor, i) not in (repo / path).read_text():
            return f"edit {i} missing from {path}"
        shown = run(["git", "show", f"HEAD:{path}"], repo, env).stdout
        if edited(anchor, i) not in shown:
            return f"edit {i} not committed in {path}"
    if run(["git", "status", "--porcelain", "--untracked-files=no"], repo, env).stdout.strip():
        return "main checkout not clean"
    return None


def worktree_of(repo: Path, branch: str, env) -> Path:
    cur = None
    for line in run(["git", "worktree", "list", "--porcelain"], repo, env).stdout.splitlines():
        if line.startswith("worktree "):
            cur = line.split(" ", 1)[1]
        elif line == f"branch refs/heads/{branch}" and cur:
            return Path(cur)
    raise RuntimeError(f"no worktree for {branch}")


def run_agents(agent):
    def timed(i):
        start = time.perf_counter()
        agent(i)
        return time.perf_counter() - start

    with ThreadPoolExecutor(len(TASKS)) as ex:
        elapsed = sorted(ex.map(timed, range(len(TASKS))))
    return {"agent_p50": statistics.median(elapsed), "agent_p95": elapsed[(95 * len(elapsed) - 1) // 100]}


def flow_git(E, repo: Path, use_wt: bool):
    env = E.env
    lock = threading.Lock()
    phases = {}

    def agent(i):
        path, anchor, symbol, spec = TASKS[i]
        br = f"agent{i}"
        with lock:  # git's own metadata (config, worktree list) is shared; harnesses serialize this
            if use_wt:
                run(["wt", "switch", "--no-cd", "--no-hooks", "--yes", "--create", br], repo, env)
                wt = worktree_of(repo, br, env)
            else:
                wt = repo.parent / f"wt-{br}"
                run(["git", "worktree", "add", "-q", "-b", br, str(wt), "main"], repo, env)
        if use_wt:
            run(["wt", "step", "copy-ignored"], wt, env)
        else:
            run(["pnpm", "install", "--offline", "--frozen-lockfile", "--config.confirmModulesPurge=false"], wt, env)
        run(["git", "grep", "-n", "-F", symbol, "--", "packages/shared/src"], wt, env)
        apply_edit(wt, path, anchor, i)
        run(spec_cmd(spec), wt, env)
        run(["git", *gwb.GIT_ID, "commit", "-qam", f"agent {i}"], wt, env)

    t0 = time.perf_counter()
    phases.update(run_agents(agent))
    phases["agents"] = time.perf_counter() - t0
    t1 = time.perf_counter()
    for i in range(len(TASKS)):
        run(["git", *gwb.GIT_ID, "merge", "-q", "--no-edit", f"agent{i}"], repo, env)
    run(FINAL_TEST, repo, env)
    phases["integrate"] = time.perf_counter() - t1
    return phases


def flow_vepo(E, repo: Path):
    env = E.env
    V = E.vepo
    phases = {}

    def agent(i):
        path, anchor, symbol, spec = TASKS[i]
        d = f"agent{i}"
        run([V, "new", d], repo, env)
        run([V, "grep", d, symbol, "packages/shared/src"], repo, env)
        run([V, "edit", d, path, "--replace", anchor, "--with", edited(anchor, i)], repo, env)
        slot = Path(run([V, "slot", "create", d], repo, env).stdout.strip())
        try:
            run(spec_cmd(spec), slot, env)
        finally:
            run([V, "slot", "remove", d], repo, env)

    t0 = time.perf_counter()
    phases.update(run_agents(agent))
    phases["agents"] = time.perf_counter() - t0
    t1 = time.perf_counter()
    run([V, "queue", "--land", "--strict", "--delete", *[f"agent{i}" for i in range(len(TASKS))], "--", *FINAL_TEST], repo, env)
    phases["integrate"] = time.perf_counter() - t1
    return phases


def one_run(flow: str, fx, pristine: Path, work: Path, vepo: Path) -> dict:
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    E = gwb.Env(fx, pristine, work, vepo)
    repo = E.copy(flow)
    if flow == "vepo":
        E.v(repo, "init")
    if flow == "Worktrunk":
        (repo / ".worktreeinclude").write_text("node_modules/\n")
        E.git(repo, "add", "-f", ".worktreeinclude")
        E.git(repo, "commit", "-qm", "worktreeinclude")
    used0 = shutil.disk_usage(work).used
    result = {"flow": flow}
    try:
        with PeakRss(work) as mem:
            t0 = time.perf_counter()
            if flow == "vepo":
                phases = flow_vepo(E, repo)
            else:
                phases = flow_git(E, repo, use_wt=(flow == "Worktrunk"))
            total = time.perf_counter() - t0
        used1 = shutil.disk_usage(work).used
        why = verify_main(repo, E.env)
        result.update(
            total_s=round(total, 3),
            phases_s={k: round(v, 3) for k, v in phases.items()},
            peak_rss_mb=round(mem.peak_kb / 1024, 1),
            disk_growth_mb=round((used1 - used0) / 1e6, 1),
            correct=why is None,
            error=why,
        )
    except Exception as exc:  # noqa: BLE001
        result.update(correct=False, error=str(exc)[-1500:])
    finally:
        for p in subprocess.run(["pgrep", "-f", f"lease start"], capture_output=True, text=True).stdout.split():
            try:
                cmd = subprocess.run(["ps", "-o", "command=", "-p", p], capture_output=True, text=True).stdout
                if str(work) in cmd:
                    os.kill(int(p), 15)
            except Exception:  # noqa: BLE001
                pass
        time.sleep(0.5)
        shutil.rmtree(work, ignore_errors=True)
    return result


def main() -> int:
    global TASKS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vepo", required=True)
    ap.add_argument("--agents", type=int, choices=(1, 2, 4, 8, 16), default=8)
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "vepo-bench" / "fixtures"))
    ap.add_argument("--out", default="e2e-results")
    ap.add_argument("--flows", default="git worktree,Worktrunk,vepo")
    args = ap.parse_args()
    TASKS = (SOURCE_TASKS + TEST_TASKS)[:args.agents]
    if bench_guard.current():
        bench_guard.current().own_load = args.agents
    machine = gwb.machine()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    bench_guard.watch_disk(out)
    vepo = Path(args.vepo).resolve()
    fx = gwb.FIXTURES["vue"]
    pristine = gwb.ensure_fixture(fx, Path(args.cache))
    for path, anchor, _, _ in TASKS:
        assert (pristine / path).read_text().count(anchor) == 1, (path, anchor)
    flows = [f for f in args.flows.split(",") if f != "Worktrunk" or shutil.which("wt")]
    results = []
    for r in range(args.runs):
        for flow in flows:  # interleave flows per run
            res = one_run(flow, fx, pristine, out / "work", vepo)
            res["run"] = r
            results.append(res)
            print(json.dumps(res), flush=True)
    summary = {}
    for flow in flows:
        ok = [x for x in results if x["flow"] == flow and x.get("correct")]
        summary[flow] = {
            "runs_correct": f"{len(ok)}/{args.runs}",
            "total_s_median": round(statistics.median(x["total_s"] for x in ok), 2) if ok else None,
            "agents_s_median": round(statistics.median(x["phases_s"]["agents"] for x in ok), 2) if ok else None,
            "integrate_s_median": round(statistics.median(x["phases_s"]["integrate"] for x in ok), 2) if ok else None,
            "peak_rss_mb_median": round(statistics.median(x["peak_rss_mb"] for x in ok), 1) if ok else None,
            "disk_growth_mb_median": round(statistics.median(x["disk_growth_mb"] for x in ok), 1) if ok else None,
        }
    meta = {"machine": machine, "tools": gwb.tool_versions(str(vepo)), "tasks": len(TASKS),
            "fixture": {"url": fx.url, "head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=pristine, capture_output=True, text=True).stdout.strip()}}
    meta["load"] = bench_guard.record()
    (out / "e2e.json").write_text(json.dumps({"meta": meta, "summary": summary, "runs": results}, indent=2))
    print(json.dumps(summary, indent=2))
    return 0 if all(r.get("correct") for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("agent_e2e_bench", main, own_load=8))
