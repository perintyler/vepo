#!/usr/bin/env python3
"""Head-to-head benchmark of everyday code-editing and Git workflows.

Implements the proof rules in GOAL.md:

* every scenario includes a single plain Git checkout as a baseline;
* every tool runs on the same pinned fixture, on the same machine, in the same
  process loop (tools are interleaved per iteration so machine noise is shared);
* a timing only counts if the tool produced the expected result (checked after
  every iteration, untimed);
* losses are reported exactly like wins.

Usage:
  python3 scripts/git_workflow_bench.py --vepo target/release/vepo \
      --repos requests,vue,linux --tier proof --out bench-results

Tiers (`--tier`), from cheapest to most expensive:

  explore  vepo only, 1 iteration, no warm-up. For "did my change move this number?".
           The default: a run without --tier is cheap and can never be published.
  compare  vepo measured (3 iterations) against competitor results stored by an earlier
           run on this machine. One anchor, plain `git worktree add`, is re-measured each
           run; if it has drifted more than 10% from its stored value, or nothing matching
           is stored, the competitors are re-measured for this run.
  proof    every tool re-measured, 7 iterations. The only tier whose results may be
           published (`render_bench.py` refuses the others); ask for it with --tier proof.

`--save-baselines` stores the competitor results of this run for later compare runs. It is
off by default: it adds the anchor measurement (a full copy of the fixture and several
`git worktree add` runs per repository) and writes under ~/.cache/vepo-bench. Nothing is
stored from a noisy run or from fewer iterations than the proof tier's.

The compare tier is for orientation only. It sets fresh vepo timings against competitor
timings from an earlier run, and the same machine can run several percent slower from
one run to the next (after a reboot, for example) without the anchor noticing. Every
compare-tier output says that differences under about 15% are not meaningful, and
compare-tier results never feed a published table.

Verification runs after every iteration in every tier.

Besides wall time (median, quartiles, minimum, maximum, p95) every row records, where the
platform allows it: CPU time of the tool's whole process tree including what it leaves
running, how long that took to go quiet after the command returned, and peak and idle
resident memory. Every scenario runs one tool twice as a noise control; the spread between
the twins is the smallest difference that scenario can show. The order of the tools changes
from round to round and is recorded, with the vepo binary's hash and revision and the
filesystems involved. `docs/BENCHMARKS.md` describes each field.

`--tools` picks which tools are measured (explore and compare only), by family:
git, worktree, sparse, worktrunk, clove, jj, ripgrep, git-grep, vepo.

Stored results live in ~/.cache/vepo-bench/baselines and are keyed by tool versions,
fixture commit, scenario, machine and the hash of this file and of proc_sampler.py.

Fixtures are cloned into --cache (default ~/.cache/vepo-bench/fixtures) at pinned
commits (`--pin name=<sha>` overrides one for a run); a cached fixture built from another
commit is prepared again. results.json records each fixture's URL, upstream commit and HEAD,
and the vepo revision from `vepo --version`; render_bench.py publishes no row without a
clean revision. Each tool gets its own APFS/reflink copy of the fixture, and vepo's
caches are redirected into the work directory so nothing outside it is touched
except `~/.cache/vepo-bench`.
"""

from __future__ import annotations

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)


import argparse
import dataclasses
import hashlib
import json
import math
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import bench_guard  # noqa: E402  (scripts/ is on sys.path when run as a script)
import proc_sampler  # noqa: E402

# --------------------------------------------------------------------------- fixtures


@dataclass
class Edit:
    path: str
    old: str
    new: str


@dataclass
class Fixture:
    name: str
    url: str
    # Upstream commit the fixture is checked out at. None fetches the default branch tip once
    # (recorded in results, but not reproducible); `--pin name=<sha>` sets it for one run.
    commit: str | None
    edit_a: Edit
    edit_b: Edit
    literal: str
    regex: str
    install: list[list[str]] = field(default_factory=list)  # run once in the pristine copy
    test: list[str] | None = None
    test_env: dict[str, str] = field(default_factory=dict)
    # Command run (untimed) inside every opened directory to prove its dependencies actually work,
    # not just that files exist.
    smoke: list[str] | None = None
    # Directory a package-scoped sparse checkout keeps (`git sparse-checkout set --cone <dir>`).
    sparse_dir: str | None = None
    # Dev dependency removed on "line B" of the lockfile-switch scenario.
    drop_dev_dep: str | None = None
    # Per-worktree dependency setup for the plain-git baselines (cwd = new worktree,
    # {main} = the primary checkout).
    worktree_deps: list[list[str]] = field(default_factory=list)
    # Everyday-command scenarios. History is fetched as `--depth history_depth` of the pinned
    # commit (deterministic), only when a history scenario runs.
    history_depth: int = 1
    log_dir: str | None = None  # `git log -- <dir>`; default: the directory of edit_a
    log_file: str | None = None  # `git log -1 -- <file>`; default: edit_a.path
    blame_path: str | None = None  # `git blame <file>`; default: edit_a.path
    # Huge tree: only the required rows (no extra working copies for optional baselines).
    lean: bool = False


FIXTURES: dict[str, Fixture] = {
    "requests": Fixture(
        name="requests",
        url="https://github.com/psf/requests",
        commit="76dfda3dbbe33933fa68700320ad889a3b97aa6a",
        edit_a=Edit(
            "src/requests/utils.py",
            '"""Returns an internal sequence dictionary update."""',
            '"""Return an internal sequence dictionary update."""',
        ),
        edit_b=Edit(
            "src/requests/utils.py",
            "    return max(0, total_length - current_position)",
            "    return max(0, (total_length - current_position))",
        ),
        literal="get_netrc_auth",
        regex=r"def [a-z_]+_header",
        install=[
            [sys.executable, "-m", "venv", ".venv"],
            [".venv/bin/pip", "-q", "install", "pytest", "urllib3", "idna", "charset_normalizer", "certifi"],
        ],
        test=[".venv/bin/python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_hooks.py"],
        smoke=[".venv/bin/python", "-c", "import pytest, urllib3, idna, charset_normalizer, certifi, requests"],
        test_env={"PYTHONPATH": "src"},
        worktree_deps=[["ln", "-s", "{main}/.venv", ".venv"]],
        history_depth=2000,
        log_dir="src/requests",
        blame_path="src/requests/models.py",
    ),
    "vue": Fixture(
        name="vue",
        url="https://github.com/vuejs/core",
        commit="c38f697f17840716c2ce6cdaba26ed7853b1c1e3",
        edit_a=Edit(
            "packages/shared/src/general.ts",
            "export const NOOP = (): void => {}",
            "export const NOOP = (): void => { /* a */ }",
        ),
        edit_b=Edit(
            "packages/shared/src/general.ts",
            "export const NO = () => false",
            "export const NO = (): boolean => false",
        ),
        literal="isPlainObject",
        regex=r"export const is[A-Z][A-Za-z]+",
        install=[["pnpm", "install", "--frozen-lockfile", "--config.confirmModulesPurge=false"]],
        test=["node_modules/.bin/vitest", "run", "packages/shared/__tests__/general.spec.ts", "--reporter=dot"],
        smoke=["node_modules/.bin/vitest", "--version"],
        drop_dev_dep="markdown-table",
        worktree_deps=[["pnpm", "install", "--offline", "--frozen-lockfile", "--config.confirmModulesPurge=false"]],
        history_depth=2000,
        log_dir="packages/runtime-core",
        blame_path="packages/runtime-core/src/renderer.ts",
    ),
    "linux": Fixture(
        name="linux",
        url="https://github.com/torvalds/linux",
        commit="c7e6e95444f8ce006354c276220cbcf1948d086a",
        edit_a=Edit("lib/string.c", "size_t strlen(const char *s)\n{\n", "size_t strlen(const char *s)\n{\n\t/* a */\n"),
        edit_b=Edit("lib/string.c", "int strcmp(const char *cs, const char *ct)\n{\n", "int strcmp(const char *cs, const char *ct)\n{\n\t/* b */\n"),
        literal="strchrnul",
        regex=r"EXPORT_SYMBOL\(str[a-z]+\)",
        sparse_dir="lib",
        # The kernel's history is merge-heavy: depth 50 is 12,105 commits. Deeper is possible
        # (depth 120 is 147,001), but one `jj log <path>` over that takes more than five minutes.
        history_depth=50,
        log_dir="lib",
        blame_path="kernel/sched/core.c",
    ),
    # Chromium scale (the published `git status` bar in GOAL.md is Chromium at 393K files).
    # About 525K files and 6 GB checked out at this commit; every working copy needs that much disk.
    "chromium": Fixture(
        name="chromium",
        url="https://github.com/chromium/chromium",
        commit="c4f8fb85b3915f271a69a70b3cf9318eabe8812e",
        edit_a=Edit(
            "base/strings/string_util.cc",
            "std::string ToLowerASCII(std::string_view str) {\n",
            "std::string ToLowerASCII(std::string_view str) {\n  // a\n",
        ),
        edit_b=Edit(
            "base/strings/string_util.cc",
            "bool ContainsOnlyChars(std::string_view input, std::string_view characters) {\n",
            "bool ContainsOnlyChars(std::string_view input, std::string_view characters) {\n  // b\n",
        ),
        literal="ContainsOnlyChars",
        regex=r"bool StartsWith\(",
        sparse_dir="base",
        history_depth=1000,  # linear history: 1,000 commits
        log_dir="base",
        blame_path="net/http/http_network_transaction_unittest.cc",
        lean=True,
    ),
}

GIT_ID = ["-c", "user.name=bench", "-c", "user.email=bench@example.invalid"]


class Usage:
    """What the child processes the harness waited for cost, over one timed window."""

    def __init__(self):
        self.cpu_s = 0.0
        self.max_rss_kb = 0.0  # largest single child (with its own waited-for descendants)
        self.unmeasured = 0  # children whose usage the interpreter did not hand over

    def add(self, ru) -> None:
        if ru is None:
            self.unmeasured += 1
            return
        self.cpu_s += ru.ru_utime + ru.ru_stime
        self.max_rss_kb = max(self.max_rss_kb, proc_sampler.maxrss_kb(ru))


# Set by run_cases around the timed steps of one case; every child started through
# `child()` (so through `sh()` and `Step.argv`) is added to it.
_USAGE: Usage | None = None


def child(argv: list[str], cwd: Path | None, env: dict | None, capture: bool = True):
    """subprocess.run(text=True), reaped with wait4 so its CPU time and peak RSS are known."""
    p, ru = proc_sampler.run(argv, cwd, env, capture)
    if _USAGE is not None:
        _USAGE.add(ru)
    return p


def sh(argv: list[str], cwd: Path, env: dict | None = None, check: bool = True, capture: bool = True):
    p = child(argv, cwd, env, capture)
    if check and p.returncode != 0:
        raise RuntimeError(f"{' '.join(argv)} (cwd={cwd}) rc={p.returncode}\n{p.stdout}\n{p.stderr}")
    return p


def clone_tree(src: Path, dst: Path) -> None:
    """Copy-on-write copy where the filesystem supports it."""
    if dst.exists():
        shutil.rmtree(dst)
    if sys.platform == "darwin":
        sh(["cp", "-cR", str(src), str(dst)], cwd=src.parent)
    else:
        sh(["cp", "-a", "--reflink=auto", str(src), str(dst)], cwd=src.parent)


def validate_fixture(fx: Fixture, repo: Path) -> None:
    for e in (fx.edit_a, fx.edit_b):
        text = (repo / e.path).read_text()
        if text.count(e.old) != 1:
            raise RuntimeError(f"{fx.name}: edit anchor must occur exactly once in {e.path}: {e.old!r}")
    if sh(["git", "status", "--porcelain", "--untracked-files=no"], cwd=repo).stdout.strip():
        raise RuntimeError(f"{fx.name}: fixture checkout is dirty")


FIXTURE_MARKER = ".bench-ready"


def fixture_base(repo: Path) -> dict | None:
    """What a prepared fixture was built from ({"url", "commit"}), or None if unknown.
    Fixtures prepared before this was recorded have a marker that says only `ok`."""
    try:
        data = json.loads((repo / FIXTURE_MARKER).read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def cached_fixture_matches(fx: Fixture, repo: Path) -> bool:
    """A prepared fixture can be reused only if it was built from the configured URL and
    pinned commit. A marker from before the commit was recorded is accepted when the pinned
    commit is the fixture's HEAD or its parent chain (the harness adds fixture commits on top)."""
    if not (repo / FIXTURE_MARKER).exists():
        return False
    base = fixture_base(repo)
    if base is not None:
        return base.get("url") == fx.url and (fx.commit is None or base.get("commit") == fx.commit)
    if fx.commit is None:
        return False
    p = sh(["git", "merge-base", "--is-ancestor", fx.commit, "HEAD"], cwd=repo, check=False)
    return p.returncode == 0


def ensure_fixture(fx: Fixture, cache: Path) -> Path:
    repo = cache / fx.name
    if cached_fixture_matches(fx, repo):
        validate_fixture(fx, repo)
        if fixture_base(repo) is None:  # an older marker: record what it was built from
            (repo / FIXTURE_MARKER).write_text(json.dumps({"url": fx.url, "commit": fx.commit}) + "\n")
        return repo
    if repo.exists():
        if (repo / FIXTURE_MARKER).exists():
            print(f"[{fx.name}] cached fixture is not at the pinned commit {fx.commit}; preparing it again", flush=True)
        shutil.rmtree(repo)
    cache.mkdir(parents=True, exist_ok=True)
    # A pinned fixture fetches exactly `fx.commit` (depth 1), never a moving branch tip. An
    # unpinned one takes the default branch tip once and records which commit that was.
    sh(["git", "init", "-q", "-b", "main", str(repo)], cwd=cache)
    sh(["git", "remote", "add", "origin", fx.url], cwd=repo)
    sh(["git", "fetch", "-q", "--depth", "1", "origin", fx.commit or "HEAD"], cwd=repo)
    sh(["git", "checkout", "-q", "-B", "main", "FETCH_HEAD"], cwd=repo)
    upstream = sh(["git", "rev-parse", "HEAD"], cwd=repo).stdout.strip()
    if fx.commit and upstream != fx.commit:
        raise RuntimeError(f"{fx.name}: fetched {upstream}, not the pinned commit {fx.commit}")
    # On case-insensitive filesystems some repos (Linux) contain colliding paths that make
    # every tool see a dirty tree. Drop them in one fixture commit so all tools share a clean HEAD.
    files = sh(["git", "ls-files"], cwd=repo).stdout.splitlines()
    seen: dict[str, list[str]] = {}
    for f in files:
        seen.setdefault(f.lower(), []).append(f)
    coll = [f for group in seen.values() if len(group) > 1 for f in group]
    if coll and sh(["git", "status", "--porcelain"], cwd=repo).stdout.strip():
        for i in range(0, len(coll), 200):
            sh(["git", "rm", "-q", "--cached", "--", *coll[i : i + 200]], cwd=repo)
        sh(["git", *GIT_ID, "commit", "-qm", "bench fixture: drop case-colliding paths"], cwd=repo)
        sh(["git", "reset", "-q", "--hard"], cwd=repo)
        sh(["git", "clean", "-fdq"], cwd=repo)
    if sh(["git", "branch", "--show-current"], cwd=repo).stdout.strip() != "main":
        sh(["git", "branch", "-q", "-M", "main"], cwd=repo)
    # Repos may install their own git hooks (husky, simple-git-hooks) that run linters/tsc on
    # commit; the benchmark measures Git, not the project's hooks.
    sh(["git", "config", "core.hooksPath", "/dev/null"], cwd=repo)
    for cmd in fx.install:
        sh(cmd, cwd=repo)
    # Installers sometimes rewrite tracked files (e.g. pnpm upgrading the lockfile format). Record
    # that as one fixture commit so every tool starts from a clean HEAD that matches the installed
    # dependencies.
    if sh(["git", "status", "--porcelain", "--untracked-files=no"], cwd=repo).stdout.strip():
        sh(["git", *GIT_ID, "commit", "-qam", "bench fixture: files rewritten by the dependency installer"], cwd=repo)
    validate_fixture(fx, repo)
    (repo / FIXTURE_MARKER).write_text(json.dumps({"url": fx.url, "commit": upstream}) + "\n")
    with open(repo / ".git" / "info" / "exclude", "a") as fh:
        fh.write(f"\n{FIXTURE_MARKER}\n")
    return repo


def fixture_record(fx: Fixture, repo: Path) -> dict:
    """What results record about a fixture: the repository URL, the upstream commit it was
    checked out at, whether that commit was pinned, and the fixture's HEAD (the upstream commit
    plus any fixture commits the harness added, which is what every tool starts from)."""
    base = fixture_base(repo) or {}
    return {
        "url": fx.url,
        "commit": base.get("commit"),
        "pinned": fx.commit is not None,
        "head": sh(["git", "rev-parse", "HEAD"], repo).stdout.strip(),
        "tracked_files": len(sh(["git", "ls-files"], repo).stdout.splitlines()),
    }


def apply_pins(pins: list[str]) -> None:
    """`--pin name=<commit>`: check the named fixture out at that commit for this run."""
    for pin in pins:
        name, _, commit = pin.partition("=")
        if name not in FIXTURES or not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise SystemExit(f"--pin {pin}: expected <fixture>=<40-hex commit>, fixtures: {', '.join(FIXTURES)}")
        FIXTURES[name] = dataclasses.replace(FIXTURES[name], commit=commit)


# --------------------------------------------------------------------------- timing


@dataclass
class Step:
    label: str
    argv: list[str] | None = None
    cwd: Path | None = None
    env: dict | None = None
    fn: Callable[[], None] | None = None


@dataclass
class Case:
    scenario: str
    tool: str
    setup: Callable[[], dict]
    steps: Callable[[dict], list[Step]]
    verify: Callable[[dict], str | None]  # None = ok, else failure reason
    teardown: Callable[[dict], None]
    note: str = ""
    # "" = nothing is dropped between iterations. Otherwise what the case's setup deletes
    # before every iteration ("cold tool cache").
    cache: str = ""
    # Set on the second copy of a case that runs as the scenario's noise control.
    control_of: str = ""
    # Set when the tool has no equivalent operation: the case is listed, not run.
    na: str = ""
    samples: list[float] = field(default_factory=list)
    # Per timed iteration, by metric name; a metric that could not be measured in an
    # iteration has no entry for it.
    metrics: dict[str, list[float]] = field(default_factory=dict)
    quiet_timeouts: int = 0
    disk_mb: list[float] = field(default_factory=list)
    first_use: list[dict] = field(default_factory=list)
    breakdown: dict[str, list[float]] = field(default_factory=dict)
    failures: list[str] = field(default_factory=list)


def run_steps(steps: list[Step], case: Case) -> float:
    total = 0.0
    for st in steps:
        t0 = time.perf_counter()
        if st.fn is not None:
            st.fn()
        else:
            p = child(st.argv, st.cwd, st.env)
            if p.returncode != 0:
                raise RuntimeError(f"step {st.label!r} failed rc={p.returncode}: {(p.stderr or p.stdout)[-600:]}")
        dt = (time.perf_counter() - t0) * 1000
        case.breakdown.setdefault(st.label, []).append(dt)
        total += dt
    return total


# Volume whose used space is sampled around each case (physical growth, so copy-on-write
# sharing counts once). Set per scenario; noisy if other processes write to the same volume.
DISK_ROOT: Path | None = None


@dataclass
class ProcScope:
    """Which processes belong to the tools of the scenario being measured."""
    work: str  # the scenario's work directory
    vepo: str  # the vepo binary under test
    preexisting: frozenset  # pids that were running before the scenario was set up


# None: no process sampling (unit tests, and harnesses that only borrow Env and sh).
PROC_SCOPE: ProcScope | None = None
# The last reason a case could not be sampled, if any did. Ends up in the metadata.
SAMPLER_ERROR: str | None = None
QUIET_TIMEOUT_S = float(os.environ.get("VEPO_BENCH_QUIET_TIMEOUT", "30"))
_DAEMONS = re.compile(r"fsmonitor--daemon|watchman")

NOISE_SUFFIX = " [noise control]"


def daemon_match(tool: str, scope: ProcScope) -> Callable[[int, proc_sampler.Proc], bool]:
    """Which processes outside the harness's own tree count as left running by `tool`.
    They must have started after the scenario's setup began. For a vepo case: processes
    of the vepo binary under test whose command line names the work directory. vepo starts
    its lease daemons, detached index builds, mounts and cache pruning as
    `vepo -C <repository> ...`, and every repository of a run is under its work directory.
    For any other case: other processes that name the work directory, or are a Git file
    monitor (fsmonitor daemon, Watchman). The sampler also follows their child processes.

    Two limits. Slots are shared between the vepo cases of a scenario, so a lease daemon
    is counted for each of them. And a Git file monitor does not name its repository, so
    one started by anything else on the machine during the scenario is counted too."""
    vepo_case = family(tool) == "vepo"
    vepo_real = os.path.realpath(scope.vepo)

    def match(pid: int, p: proc_sampler.Proc) -> bool:
        if pid in scope.preexisting:
            return False
        argv0 = p.cmd.split(" ", 1)[0]
        is_vepo = argv0 == scope.vepo or (os.path.basename(argv0) == "vepo" and os.path.realpath(argv0) == vepo_real)
        if vepo_case:
            return is_vepo and scope.work in p.cmd
        return not is_vepo and (scope.work in p.cmd or bool(_DAEMONS.search(p.cmd)))

    return match


def start_sampler(case: Case) -> proc_sampler.Sampler | None:
    global SAMPLER_ERROR
    if PROC_SCOPE is None:
        return None
    try:
        return proc_sampler.Sampler(daemon_match(case.tool, PROC_SCOPE)).start()
    except Exception as exc:  # noqa: BLE001
        SAMPLER_ERROR = str(exc)[:300]
        return None


def iteration_metrics(usage: Usage, tree: dict | None) -> dict[str, float]:
    """Metrics of one iteration. Only what was measured: a missing key means unknown
    (no `quiet_ms` when the tree was sampled means it was still busy at the timeout)."""
    m: dict[str, float] = {}
    waited = usage.unmeasured == 0
    if waited:
        m["cpu_waited_ms"] = usage.cpu_s * 1000
    if tree is None:
        return m
    m["cpu_detached_ms"] = tree["detached_cpu_s"] * 1000
    if waited:
        m["cpu_ms"] = m["cpu_waited_ms"] + m["cpu_detached_ms"]
        # A child that came and went between two samples is still in the peak.
        m["peak_rss_mb"] = max(tree["peak_rss_kb"], usage.max_rss_kb) / 1024
    if tree["quiet_s"] is not None:
        m["quiet_ms"] = tree["quiet_s"] * 1000
        m["idle_rss_mb"] = tree["idle_rss_kb"] / 1024
    return m


def round_order(n: int, r: int) -> list[int]:
    """Order of the `n` cases in round `r` (0-based, warm-up rounds included).

    Round 0 is the order the scenario declares, because some cases lean on it (a warm pool
    is warm because the cold-pool case ran first). Later rounds are rows of a Williams
    design: over n rounds every case runs in every position, and which case ran just
    before it keeps changing, so no tool always inherits the same predecessor's page cache
    and background work."""
    if n <= 1 or r == 0:
        return list(range(n))
    base, lo, hi = [0], 1, n - 1
    while lo <= hi:
        base.append(lo)
        lo += 1
        if lo <= hi:
            base.append(hi)
            hi -= 1
    row = [(b + r) % n for b in base]
    return row[::-1] if (r // n) % 2 else row


def run_cases(cases: list[Case], iterations: int, warmup: int,
              on_round: Callable[[int], None] | None = None) -> list[dict]:
    """Runs every case `warmup + iterations` times, tools interleaved within each round.
    Returns the order the tools ran in, per round."""
    global _USAGE, SAMPLER_ERROR
    orders = []
    for i in range(warmup + iterations):
        ran = []
        for case in (cases[k] for k in round_order(len(cases), i)):
            if case.na or len(case.failures) >= 2:
                continue
            ran.append(case.tool)
            state = None
            try:
                state = case.setup()
                usage, sampler = Usage(), start_sampler(case)
                used0 = shutil.disk_usage(DISK_ROOT).used if DISK_ROOT else None
                _USAGE = usage
                try:
                    ms = run_steps(case.steps(state), case)
                except BaseException:
                    if sampler:
                        sampler.stop()
                    raise
                finally:
                    _USAGE = None
                used1 = shutil.disk_usage(DISK_ROOT).used if DISK_ROOT else None
                # Untimed: wait until what the tool left running has gone quiet, so its
                # late work is charged to it and does not overlap the next case.
                tree = sampler.finish(QUIET_TIMEOUT_S) if sampler else None
                if sampler and tree is None:
                    SAMPLER_ERROR = sampler.error
                measured = iteration_metrics(usage, tree)
                # Keep first use separate. A lazy checkout can defer both blob
                # loads and Git's index until the corresponding first read.
                why = case.verify(state)
                first_use = state.get("first_use")
                if why:
                    raise RuntimeError(f"wrong result: {why}")
                if i >= warmup:
                    if first_use and used0 is not None:
                        first_use["total_disk_mb"] = round((shutil.disk_usage(DISK_ROOT).used - used0) / 1e6, 3)
                        first_use["open_ms"] = round(ms, 3)
                        case.first_use.append(first_use)
                    case.samples.append(ms)
                    for name, value in measured.items():
                        case.metrics.setdefault(name, []).append(value)
                    if tree is not None and "quiet_ms" not in measured:
                        case.quiet_timeouts += 1
                    if used0 is not None:
                        case.disk_mb.append((used1 - used0) / 1e6)
                else:  # discard warmup breakdowns too
                    for v in case.breakdown.values():
                        v.pop()
            except Exception as exc:  # noqa: BLE001
                case.failures.append(str(exc)[:800])
                for v in case.breakdown.values():
                    if len(v) > len(case.samples):
                        v.pop()
            finally:
                if state is not None:
                    try:
                        case.teardown(state)
                    except Exception as exc:  # noqa: BLE001
                        case.failures.append(f"teardown: {exc}"[:400])

        orders.append({"warmup": i < warmup, "order": ran})
        if i >= warmup and on_round is not None:
            on_round(i - warmup + 1)
    return orders


def p95(sorted_samples: list[float]) -> tuple[float, bool]:
    """(95th percentile, whether it is simply the maximum). Nearest rank, no interpolation:
    with fewer than 20 samples the 95th percentile is the largest one."""
    n = len(sorted_samples)
    if n < 20:
        return sorted_samples[-1], True
    return sorted_samples[math.ceil(0.95 * n) - 1], False


def summarize(case: Case) -> dict:
    s = sorted(case.samples)
    out = {
        "scenario": case.scenario,
        "tool": case.tool,
        "note": case.note,
        "n": len(s),
        "failures": case.failures,
    }
    if case.na:
        out["na"] = case.na
    if s:
        q = statistics.quantiles(s, n=4) if len(s) >= 2 else [s[0]] * 3
        out.update(
            median_ms=round(statistics.median(s), 2),
            p25_ms=round(q[0], 2),
            p75_ms=round(q[2], 2),
            min_ms=round(s[0], 2),
            max_ms=round(s[-1], 2),
            p95_ms=round(p95(s)[0], 2),
            p95_is_max=p95(s)[1],
            breakdown_median_ms={k: round(statistics.median(v), 2) for k, v in case.breakdown.items() if v},
        )
        out["cache_state"] = case.cache or "warm"
        # Medians over the iterations in which each was measured. Absent = not measured.
        for name, values in case.metrics.items():
            if values:
                out[name] = round(statistics.median(values), 2)
        if case.quiet_timeouts:
            out["quiet_timeouts"] = case.quiet_timeouts
    if case.control_of:
        out["noise_control_of"] = case.control_of
    if case.first_use:
        out["first_use"] = case.first_use
    if case.disk_mb:
        out["disk_growth_mb_median"] = round(statistics.median(case.disk_mb), 1)
    return out


# --------------------------------------------------------------------------- environment


class Env:
    def __init__(self, fx: Fixture, pristine: Path, work: Path, vepo: Path, tools: set[str] | None = None):
        self.tools = tools  # families to measure; None = all
        self.slot_focus = False
        self.fx = fx
        self.pristine = pristine
        self.work = work / fx.name
        self.vepo = str(vepo)
        self.work.mkdir(parents=True, exist_ok=True)
        vc = self.work / "vepo-cache"
        self.env = dict(os.environ)
        self.env.pop("VEPO_LAZY_SLOT", None)
        self.env.update(
            VEPO_SKELETON_DIR=str(vc / "skeletons"),
            VEPO_CACHE_DIR=str(vc / "cache"),
            VEPO_INDEX_DIR=str(vc / "index"),
            VEPO_DEP_CACHE_DIR=str(vc / "deps"),
            VEPO_NO_SHIM="1",
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=str(self.work / "gitconfig"),
            JJ_CONFIG=str(self.work / "jj-config.toml"),
            WORKTRUNK_CONFIG_PATH=str(self.work / "wt-config.toml"),
        )
        (self.work / "jj-config.toml").write_text(
            '[user]\nname = "bench"\nemail = "bench@example.invalid"\n'
            '[snapshot]\nmax-new-file-size = "64MiB"\nauto-track = "none()"\n'
        )
        (self.work / "wt-config.toml").write_text("")
        # Neutral Git config for every tool (vepo shells out to git too): no user hooks,
        # filters or editors from the host's global config.
        (self.work / "gitconfig").write_text(
            "[user]\n\tname = bench\n\temail = bench@example.invalid\n[init]\n\tdefaultBranch = main\n"
            "[core]\n\thooksPath = /dev/null\n"
        )
        self.test_env = dict(self.env)
        self.test_env.update(fx.test_env)
        self.clove_repos: list[Path] = []
        # Run after a scenario (daemons to stop, slots to release), last registered first.
        self.cleanups: list[Callable[[], None]] = []

    def wants(self, fam: str) -> bool:
        """Whether this run measures the tool family `fam`. Scenarios skip the setup of the rest."""
        if self.slot_focus and fam in SLOT_FOCUS_SKIPS:
            return False
        return self.tools is None or fam in self.tools

    def cleanup(self) -> None:
        while self.cleanups:
            try:
                self.cleanups.pop()()
            except Exception as exc:  # noqa: BLE001
                print(f"  cleanup: {exc}", flush=True)

    def copy(self, tool: str, src: Path | None = None) -> Path:
        dst = self.work / tool / self.fx.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        clone_tree(src or self.pristine, dst)
        # A copied checkout has new inodes/ctimes, so Git's index stat cache is stale and the next
        # Git command would rehash every file. A real working copy has a fresh index; refresh it
        # untimed so no tool (Git, jj or vepo) pays for the copy.
        sh(["git", "update-index", "-q", "--refresh"], dst, self.env, check=False)
        return dst

    def clove_init(self, repo: Path) -> None:
        """Build clove's golden image for `repo` (untimed setup): base = local `main`, no fetch,
        so clones start from the pinned fixture commit."""
        for key, value in (("base", "main"), ("fetch", "false")):
            sh(["clove", "config", "set", key, value, "--layer", "you"], repo, self.env)
        sh(["clove", "init", "-y", "--json"], repo, self.env)
        self.clove_repos.append(repo)

    def clove_cleanup(self) -> None:
        for repo in self.clove_repos:
            sh(["clove", "deinit", "--all", "--force"], repo, self.env, check=False)
        self.clove_repos.clear()

    def git(self, repo: Path, *args: str, check=True):
        return sh(["git", *GIT_ID, *args], cwd=repo, env=self.env, check=check)

    def v(self, repo: Path, *args: str, check=True):
        return sh([self.vepo, *args], cwd=repo, env=self.env, check=check)

    def apply(self, root: Path, e: Edit) -> None:
        p = root / e.path
        text = p.read_text()
        if text.count(e.old) != 1:
            raise RuntimeError(f"anchor missing in {p}")
        p.write_text(text.replace(e.old, e.new))

    def expected(self, *edits: Edit) -> str:
        text = (self.pristine / edits[0].path).read_text()
        for e in edits:
            text = text.replace(e.old, e.new)
        return text


# --------------------------------------------------------------------------- scenarios


def scenario_start_edit(E: Env) -> list[Case]:
    """Start a line of work, make one edit, and have it recorded so you could switch away."""
    fx, ea = E.fx, E.fx.edit_a
    want = E.expected(ea)
    cases = []

    if E.wants("git"):
        g = E.copy("git")
        cases.append(Case(
            "start+edit", "git (single checkout)",
            setup=lambda: {"n": "line"},
            steps=lambda s: [
                Step("switch -c", ["git", "switch", "-q", "-c", s["n"]], g, E.env),
                Step("edit", fn=lambda: E.apply(g, ea)),
                Step("commit", ["git", *GIT_ID, "commit", "-qam", "edit"], g, E.env),
            ],
            verify=lambda s: None if E.git(g, "show", f"{s['n']}:{ea.path}").stdout == want else "content",
            teardown=lambda s: (E.git(g, "switch", "-q", "main"), E.git(g, "branch", "-qD", s["n"])),
        ))

    if E.wants("worktree"):
        w = E.copy("worktree")
        wt = E.work / "worktree" / "wt-line"
        cases.append(Case(
            "start+edit", "git worktree",
            setup=lambda: {"n": "line"},
            steps=lambda s: [
                Step("worktree add", ["git", "worktree", "add", "-q", "-b", s["n"], str(wt)], w, E.env),
                Step("edit", fn=lambda: E.apply(wt, ea)),
                Step("commit", ["git", *GIT_ID, "commit", "-qam", "edit"], wt, E.env),
            ],
            verify=lambda s: None if E.git(w, "show", f"{s['n']}:{ea.path}").stdout == want else "content",
            teardown=lambda s: (E.git(w, "worktree", "remove", "--force", str(wt)), E.git(w, "branch", "-qD", s["n"])),
            note="tracked files only; no dependencies in the new worktree",
        ))

    if E.wants("sparse") and fx.sparse_dir:
        sp = E.copy("sparse")
        spw = E.work / "sparse" / "wt-line"
        cases.append(Case(
            "start+edit", f"git worktree (sparse: {fx.sparse_dir}/)",
            setup=lambda: {"n": "line"},
            steps=lambda s: [
                Step("worktree add --no-checkout", ["git", "worktree", "add", "-q", "--no-checkout", "-b", s["n"], str(spw), "main"], sp, E.env),
                Step("sparse-checkout set", ["git", "sparse-checkout", "set", "--cone", fx.sparse_dir], spw, E.env),
                Step("checkout", ["git", "checkout", "-q"], spw, E.env),
                Step("edit", fn=lambda: E.apply(spw, ea)),
                Step("commit", ["git", *GIT_ID, "commit", "-qam", "edit"], spw, E.env),
            ],
            verify=lambda s: None if E.git(sp, "show", f"{s['n']}:{ea.path}").stdout == want else "content",
            teardown=lambda s: (E.git(sp, "worktree", "remove", "--force", str(spw)), E.git(sp, "branch", "-qD", s["n"])),
            note=f"cone-mode sparse checkout of {fx.sparse_dir}/ only",
        ))

    if E.wants("clove") and shutil.which("clove"):
        cs = E.copy("clove")
        E.clove_init(cs)

        def cs_steps(s):
            def new():
                out = sh(["clove", "new", s["n"], "--base", "main", "--no-fetch", "--no-cd", "--json"], cs, E.env).stdout
                s["path"] = Path(json.loads(out)["path"])

            return [
                Step("clove new", fn=new),
                Step("edit", fn=lambda: E.apply(s["path"], ea)),
                Step("commit", fn=lambda: sh(["git", *GIT_ID, "commit", "-qam", "edit"], s["path"], E.env)),
            ]

        cases.append(Case(
            "start+edit", "clove",
            setup=lambda: {"n": f"line-{time.monotonic_ns()}"},
            steps=cs_steps,
            verify=lambda s: None if E.git(cs, "show", f"{s['n']}:{ea.path}").stdout == want else "content",
            # `clove rm` keeps a branch holding commits the base lacks; delete it so the next
            # iteration starts a fresh line of work.
            teardown=lambda s: (
                sh(["clove", "rm", "--all", "--purge", "--force"], cs, E.env, check=False),
                E.git(cs, "branch", "-D", s["n"], check=False),
            ),
            note="golden image built before timing (clove init)",
        ))

    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("jj")
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        sh(["jj", "st"], j, E.env)
        cases.append(Case(
            "start+edit", "jj",
            setup=lambda: {"base": sh(["jj", "log", "--no-graph", "-r", "@", "-T", "change_id"], j, E.env).stdout.strip()},
            steps=lambda s: [
                Step("jj new", ["jj", "new", "-m", "edit"], j, E.env),
                Step("edit", fn=lambda: E.apply(j, ea)),
                Step("snapshot", ["jj", "status"], j, E.env),
            ],
            verify=lambda s: None if sh(["jj", "file", "show", "-r", "@", ea.path], j, E.env).stdout == want else "content",
            teardown=lambda s: (sh(["jj", "abandon", "@"], j, E.env), sh(["jj", "edit", s["base"]], j, E.env)),
        ))

    if E.wants("vepo"):
        v = E.copy("vepo")
        E.v(v, "init")
        cases.append(Case(
            "start+edit", "vepo",
            setup=lambda: {"n": "line"},
            steps=lambda s: [
                Step("new", [E.vepo, "new", s["n"]], v, E.env),
                Step("edit", [E.vepo, "edit", s["n"], ea.path, "--replace", ea.old, "--with", ea.new], v, E.env),
            ],
            verify=lambda s: None if E.v(v, "read", s["n"], ea.path).stdout == want else "content",
            teardown=lambda s: E.v(v, "drop", s["n"]),
        ))
    return cases


def _prepare_two_lines_git(E: Env, repo: Path) -> None:
    for name, e in (("line-a", E.fx.edit_a), ("line-b", E.fx.edit_b)):
        E.git(repo, "switch", "-q", "-c", name, "main")
        E.apply(repo, e)
        E.git(repo, "commit", "-qam", name)
    E.git(repo, "switch", "-q", "main")


def _prepare_two_lines_vepo(E: Env, repo: Path) -> None:
    E.v(repo, "init")
    for name, e in (("line-a", E.fx.edit_a), ("line-b", E.fx.edit_b)):
        E.v(repo, "new", name)
        E.v(repo, "edit", name, e.path, "--replace", e.old, "--with", e.new)


def scenario_switch(E: Env) -> list[Case]:
    """Switch to line A and run the tests, then switch to line B and run the tests."""
    fx = E.fx
    if not fx.test:
        return []
    want_a, want_b = E.expected(fx.edit_a), E.expected(fx.edit_b)
    path = fx.edit_a.path
    cases = []

    if E.wants("git"):
        g = E.copy("git-switch")
        _prepare_two_lines_git(E, g)
        cases.append(Case(
            "switch+test", "git (single checkout)",
            setup=lambda: {},
            steps=lambda s: [
                Step("switch A", ["git", "switch", "-q", "line-a"], g, E.env),
                Step("test A", fx.test, g, E.test_env),
                Step("switch B", ["git", "switch", "-q", "line-b"], g, E.env),
                Step("test B", fx.test, g, E.test_env),
            ],
            verify=lambda s: None if (g / path).read_text() == want_b else "content",
            teardown=lambda s: E.git(g, "switch", "-q", "main"),
        ))

    if E.wants("worktree"):
        w = E.copy("worktree-switch")
        _prepare_two_lines_git(E, w)
        wts = {}
        for name in ("line-a", "line-b"):
            p = E.work / "worktree-switch" / f"wt-{name}"
            E.git(w, "worktree", "add", "-q", str(p), name)
            for cmd in fx.worktree_deps:
                sh([c.replace("{main}", str(w)) for c in cmd], p, E.env)
            wts[name] = p
        cases.append(Case(
            "switch+test", "git worktree (already open)",
            setup=lambda: {},
            steps=lambda s: [
                Step("test A", fx.test, wts["line-a"], E.test_env),
                Step("test B", fx.test, wts["line-b"], E.test_env),
            ],
            verify=lambda s: None if (wts["line-a"] / path).read_text() == want_a else "content",
            teardown=lambda s: None,
            note="worktrees and their dependencies created before timing",
        ))

    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("jj-switch")
        _prepare_two_lines_git(E, j)
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        cases.append(Case(
            "switch+test", "jj",
            setup=lambda: {},
            steps=lambda s: [
                Step("edit A", ["jj", "new", "line-a"], j, E.env),
                Step("test A", fx.test, j, E.test_env),
                Step("edit B", ["jj", "new", "line-b"], j, E.env),
                Step("test B", fx.test, j, E.test_env),
            ],
            verify=lambda s: None if (j / path).read_text() == want_b else "content",
            teardown=lambda s: sh(["jj", "new", "main"], j, E.env),
        ))

    if E.wants("vepo"):
        v = E.copy("vepo-switch")
        _prepare_two_lines_vepo(E, v)
        cases.append(Case(
            "switch+test", "vepo run",
            setup=lambda: {},
            steps=lambda s: [
                Step("run A", [E.vepo, "run", "line-a", "--no-capture", "--", *fx.test], v, E.test_env),
                Step("run B", [E.vepo, "run", "line-b", "--no-capture", "--", *fx.test], v, E.test_env),
            ],
            verify=lambda s: None if E.v(v, "read", "line-b", path).stdout == want_b else "content",
            teardown=lambda s: None,
        ))

        vs = E.copy("vepo-slot-switch")
        _prepare_two_lines_vepo(E, vs)
        slots = {n: Path(E.v(vs, "slot", "create", n).stdout.strip()) for n in ("line-a", "line-b")}
        cases.append(Case(
            "switch+test", "vepo slot (already open)",
            setup=lambda: {},
            steps=lambda s: [
                Step("test A", fx.test, slots["line-a"], E.test_env),
                Step("test B", fx.test, slots["line-b"], E.test_env),
            ],
            verify=lambda s: None if (slots["line-a"] / path).read_text() == want_a else "content",
            teardown=lambda s: None,
            note="slots created before timing",
        ))
    return cases


def scenario_open_n(E: Env, n: int) -> list[Case]:
    """Have N lines of work open as runnable directories (with dependencies where the repo has them)."""
    fx = E.fx
    cases = []
    probe = fx.edit_a.path

    expected = (E.pristine / probe).read_bytes()
    lazy_trial = os.environ.get("VEPO_BENCH_LAZY_SLOT") == "1"

    def runnable(paths, state=None, *, sparse=False, lazy=False) -> str | None:
        """Untimed: every directory has the source file and, where the fixture has dependencies,
        can actually load them."""
        first = {} if state is None else state.setdefault("first_use", {})
        for p in paths:
            start = time.perf_counter()
            if not (Path(p) / probe).is_file() or (Path(p) / probe).read_bytes() != expected:
                return f"{p}: {probe} missing or wrong content"
            if lazy_trial:
                first["probe_ms"] = first.get("probe_ms", 0) + (time.perf_counter() - start) * 1000
                if lazy and fx.sparse_dir and not (Path(p) / ".git").is_file():
                    return f"{p}: expected a virtual mount"
                start = time.perf_counter()
                if E.git(Path(p), "ls-files", "--error-unmatch", "--", probe).stdout.strip() != probe:
                    return f"{p}: wrong Git index"
                first["git_ms"] = first.get("git_ms", 0) + (time.perf_counter() - start) * 1000
                if fx.name == "linux" and not sparse:
                    other = "include/linux/kernel.h"
                    if (Path(p) / other).read_bytes() != (E.pristine / other).read_bytes():
                        return f"{p}: wrong out-of-cone content"
            if fx.smoke:
                r = sh(fx.smoke, Path(p), E.test_env, check=False)
                if r.returncode != 0:
                    return f"{p}: smoke failed: {(r.stderr or r.stdout)[-200:]}"
        return None

    if E.wants("worktree"):
        w = E.copy(f"worktree-open{n}")

        def wt_steps(s):
            steps = []
            for i in range(n):
                p = E.work / f"worktree-open{n}" / f"wt{i}"
                steps.append(Step("worktree add", ["git", "worktree", "add", "-q", "--detach", str(p), "main"], w, E.env))
                for cmd in fx.worktree_deps:
                    steps.append(Step("deps", [c.replace("{main}", str(w)) for c in cmd], p, E.env))
            return steps

        def wt_teardown(s):
            for i in range(n):
                p = E.work / f"worktree-open{n}" / f"wt{i}"
                E.git(w, "worktree", "remove", "--force", str(p), check=False)
            E.git(w, "worktree", "prune")

        cases.append(Case(
            f"open {n}", "git worktree", setup=lambda: {}, steps=wt_steps,
            verify=lambda s: runnable([E.work / f"worktree-open{n}" / f"wt{i}" for i in range(n)], s),
            teardown=wt_teardown,
            note="sequential; deps: " + (" ".join(fx.worktree_deps[0]) if fx.worktree_deps else "none"),
        ))

    if E.wants("sparse") and fx.sparse_dir:
        sp = E.copy(f"sparse-open{n}")

        def sp_steps(s):
            steps = []
            for i in range(n):
                p = E.work / f"sparse-open{n}" / f"sp{i}"
                steps += [
                    Step("worktree add --no-checkout", ["git", "worktree", "add", "-q", "--no-checkout", "--detach", str(p), "main"], sp, E.env),
                    Step("sparse-checkout set", ["git", "sparse-checkout", "set", "--cone", fx.sparse_dir], p, E.env),
                    Step("checkout", ["git", "checkout", "-q"], p, E.env),
                ]
            return steps

        def sp_teardown(s):
            for i in range(n):
                E.git(sp, "worktree", "remove", "--force", str(E.work / f"sparse-open{n}" / f"sp{i}"), check=False)
            E.git(sp, "worktree", "prune")

        cases.append(Case(
            f"open {n}", f"git worktree (sparse: {fx.sparse_dir}/)", setup=lambda: {}, steps=sp_steps,
            verify=lambda s: runnable([E.work / f"sparse-open{n}" / f"sp{i}" for i in range(n)], s, sparse=True),
            teardown=sp_teardown,
            note=f"cone-mode sparse checkout of {fx.sparse_dir}/ only (not the whole tree)",
        ))

    if E.wants("clove") and shutil.which("clove"):
        cl = E.copy(f"clove-open{n}")
        E.clove_init(cl)

        def cl_steps(s):
            s["paths"] = []

            def make(i):
                def f():
                    out = sh(["clove", "new", f"s{i}", "--base", "main", "--no-fetch", "--no-cd", "--json"], cl, E.env).stdout
                    s["paths"].append(Path(json.loads(out)["path"]))
                return f

            return [Step("clove new", fn=make(i)) for i in range(n)]

        cases.append(Case(
            f"open {n}", "clove", setup=lambda: {}, steps=cl_steps,
            verify=lambda s: runnable(s["paths"], s),
            teardown=lambda s: sh(["clove", "rm", "--all", "--purge", "--force"], cl, E.env, check=False),
            note="clove new from a golden image built before timing (clove init)",
        ))

    if E.wants("worktrunk") and shutil.which("wt"):
        t = E.copy(f"wt-open{n}")
        (t / ".worktreeinclude").write_text("node_modules/\n.venv/\n")
        E.git(t, "add", "-f", ".worktreeinclude")
        E.git(t, "commit", "-qm", "worktreeinclude")

        def wt_paths():
            out = sh(["git", "worktree", "list", "--porcelain"], t, E.env).stdout
            return [Path(l.split(" ", 1)[1]) for l in out.splitlines() if l.startswith("worktree ")][1:]

        def wtr_steps(s):
            steps = []
            for i in range(n):
                steps.append(Step("wt switch --create", ["wt", "switch", "--no-cd", "--no-hooks", "--yes", "--create", f"b{i}"], t, E.env))
            steps.append(Step("copy-ignored", fn=lambda: [sh(["wt", "step", "copy-ignored"], p, E.env) for p in wt_paths()]))
            return steps

        def wtr_teardown(s):
            for p in wt_paths():
                E.git(t, "worktree", "remove", "--force", str(p), check=False)
            E.git(t, "worktree", "prune")
            for i in range(n):
                E.git(t, "branch", "-qD", f"b{i}", check=False)

        cases.append(Case(
            f"open {n}", "Worktrunk", setup=lambda: {}, steps=wtr_steps,
            verify=lambda s: runnable(wt_paths(), s) if len(wt_paths()) == n else "missing worktrees",
            teardown=wtr_teardown, note="wt switch --create + wt step copy-ignored (reflink copies of node_modules/.venv)",
        ))

    if E.wants("vepo"):
        v = E.copy(f"vepo-open{n}")
        E.v(v, "init")

        def v_teardown(s):
            for i in range(n):
                E.v(v, "slot", "remove", f"s{i}", check=s.get("lazy", False))
                E.v(v, "drop", f"s{i}", check=False)

        def v_verify(s):
            paths = []
            for i in range(n):
                p = E.v(v, "slot", "path", f"s{i}", check=False).stdout.strip()
                if not p:
                    return f"slot s{i} missing"
                paths.append(Path(p))
            return runnable(paths, s, lazy=s.get("lazy", False))

        cases.append(Case(
            f"open {n}", "vepo slot (cold pool)",
            setup=lambda: (shutil.rmtree(E.work / "vepo-cache" / "skeletons", ignore_errors=True), {})[1],
            steps=lambda s: [Step("slot create", [E.vepo, "slot", "create", f"s{i}"], v, E.env) for i in range(n)],
            verify=v_verify, teardown=v_teardown, note="sequential; pool deleted before each iteration",
            cache="cold tool cache",
        ))
        cases.append(Case(
            f"open {n}", "vepo slot (warm pool)",
            setup=lambda: {},
            steps=lambda s: [Step("slot create", [E.vepo, "slot", "create", f"s{i}"], v, E.env) for i in range(n)],
            verify=v_verify, teardown=v_teardown, note="sequential; slots released by the previous iteration are reused",
        ))
        if lazy_trial:
            # Isolate this case from the skeleton, dependency and index caches
            # of both native rows. The initialized Git checkout is shared.
            cache = E.work / "lazy-cache"
            env = dict(E.env, VEPO_LAZY_SLOT="1", VEPO_SKELETON_DIR=str(cache / "pool"),
                       VEPO_INDEX_DIR=str(cache / "index"), VEPO_CACHE_DIR=str(cache / "cache"),
                       VEPO_DEP_CACHE_DIR=str(cache / "deps"))

            def empty_cache():
                # Never recursively remove a cache containing a live mount.
                if cache.exists():
                    if any((cache / "pool").glob("*/lazy-*")):
                        raise RuntimeError("lazy mount still present after teardown")
                    shutil.rmtree(cache)
                return {"lazy": True}

            cases.append(Case(
                f"open {n}", "vepo slot (lazy trial, cold)",
                setup=empty_cache,
                steps=lambda s: [Step("slot create", [E.vepo, "slot", "create", f"s{i}"], v, env) for i in range(n)],
                verify=v_verify, teardown=v_teardown,
                note="VEPO_LAZY_SLOT=1, empty caches, native fallback for dependency projects",
                cache="cold tool cache",
            ))
        cases.append(Case(
            f"open {n}", "vepo new (no directory)",
            setup=lambda: {},
            steps=lambda s: [Step("new", [E.vepo, "new", f"d{i}"], v, E.env) for i in range(n)],
            verify=lambda s: None,
            teardown=lambda s: E.v(v, "drop", *[f"d{i}" for i in range(n)]),
            note="lines of work that are edited without a checkout",
        ))
    return cases


def scenario_edit_test(E: Env) -> list[Case]:
    """Make one edit and run the tests against it."""
    fx, ea = E.fx, E.fx.edit_a
    if not fx.test:
        return []
    cases = []
    if E.wants("git"):
        g = E.copy("git-loop")
        cases.append(Case(
            "edit+test", "git (single checkout)",
            setup=lambda: {},
            steps=lambda s: [Step("edit", fn=lambda: E.apply(g, ea)), Step("test", fx.test, g, E.test_env)],
            verify=lambda s: None if (g / ea.path).read_text() == E.expected(ea) else "content",
            teardown=lambda s: E.git(g, "checkout", "-q", "--", ea.path),
        ))
    if E.wants("vepo"):
        v = E.copy("vepo-loop")
        E.v(v, "init")
        cases.append(Case(
            "edit+test", "vepo edit + run",
            setup=lambda: (E.v(v, "new", "loop", "--force"), {})[1],
            steps=lambda s: [
                Step("edit", [E.vepo, "edit", "loop", ea.path, "--replace", ea.old, "--with", ea.new], v, E.env),
                Step("run", [E.vepo, "run", "loop", "--no-capture", "--", *fx.test], v, E.test_env),
            ],
            verify=lambda s: None if E.v(v, "read", "loop", ea.path).stdout == E.expected(ea) else "content",
            teardown=lambda s: E.v(v, "drop", "loop"),
        ))
        vs = E.copy("vepo-slot-loop")
        E.v(vs, "init")
        slot = Path(E.v(vs, "slot", "create", "loop").stdout.strip())
        cases.append(Case(
            "edit+test", "vepo slot (already open)",
            setup=lambda: {},
            steps=lambda s: [Step("edit", fn=lambda: E.apply(slot, ea)), Step("test", fx.test, slot, E.test_env)],
            verify=lambda s: None if (slot / ea.path).read_text() == E.expected(ea) else "content",
            teardown=lambda s: (slot / ea.path).write_text((E.pristine / ea.path).read_text()),
        ))
    return cases


def _grep_files_rg(out: str) -> set[str]:
    return {l.strip().removeprefix("./") for l in out.splitlines() if l.strip()}


def _grep_files_vepo(out: str) -> set[str]:
    files = set()
    for l in out.splitlines():
        m = re.match(r"\s*(\S.*?):\d+:", l)
        if m:
            files.add(m.group(1))
    return files


def scenario_search(E: Env) -> list[Case]:
    fx = E.fx
    cases = []
    g = E.copy("search")
    if E.wants("vepo"):
        E.v(g, "init")
        E.v(g, "new", "s")
    for kind, pat in (("literal", fx.literal), ("regex", fx.regex)):
        fixed = ["-F"] if kind == "literal" else []
        truth = _grep_files_rg(sh(["git", "grep", "-l", *(["-F"] if kind == "literal" else ["-E"]), pat, "HEAD"], g, E.env).stdout.replace("HEAD:", ""))

        def check(out_files, truth=truth):
            return None if out_files == truth else f"files differ: missing={sorted(truth - out_files)[:3]} extra={sorted(out_files - truth)[:3]}"

        if E.wants("ripgrep"):
            rg_box = {}
            cases.append(Case(
                f"search {kind}", "ripgrep", setup=lambda: {},
                steps=lambda s, fixed=fixed, pat=pat, rg_box=rg_box: [Step("rg", fn=lambda: rg_box.__setitem__("o", sh(["rg", "-l", "--hidden", "-g", "!.git", "-g", "!.vepo", "-g", "!node_modules", "-g", "!.venv", *fixed, pat, "."], g, E.env, check=False).stdout))],
                verify=lambda s, rg_box=rg_box, check=check: check(_grep_files_rg(rg_box["o"])),
                teardown=lambda s: None,
            ))
        if E.wants("git-grep"):
            gg_box = {}
            cases.append(Case(
                f"search {kind}", "git grep", setup=lambda: {},
                steps=lambda s, kind=kind, pat=pat, gg_box=gg_box: [Step("git grep", fn=lambda: gg_box.__setitem__("o", sh(["git", "grep", "-l", *(["-F"] if kind == "literal" else ["-E"]), pat], g, E.env, check=False).stdout))],
                verify=lambda s, gg_box=gg_box, check=check: check(_grep_files_rg(gg_box["o"])),
                teardown=lambda s: None,
            ))
        if E.wants("vepo"):
            base_oid = E.git(g, "rev-parse", "HEAD").stdout.strip()
            idx_dir = E.work / "vepo-cache" / "index"

            def build_index(base_oid=base_oid):
                # Synchronous, untimed: what a previous `vepo grep` leaves behind in the background.
                E.v(g, "__build-index", base_oid)
                return {}

            def wait_for_background_build(s, deadline_s=60.0):
                # A cold query on a large enough tree starts a detached index build, marked by a
                # `vepo-index-build-*` file in the temp dir until it finishes. Let it finish so it does
                # not overlap the next timed case. Small trees never start one.
                import tempfile
                tmp = Path(tempfile.gettempdir())
                time.sleep(0.05)
                t0 = time.time()
                while time.time() - t0 < deadline_s and any(tmp.glob("vepo-index-build-*")):
                    time.sleep(0.05)

            for warm in (False, True):
                vb = {}
                cases.append(Case(
                    f"search {kind}", f"vepo grep ({'warm' if warm else 'cold'} index)",
                    setup=build_index if warm else (lambda: (shutil.rmtree(idx_dir, ignore_errors=True), {})[1]),
                    steps=lambda s, pat=pat, vb=vb, kind=kind: [Step("vepo grep", fn=lambda: vb.__setitem__("o", E.v(g, "grep", "s", re.escape(pat) if kind == "literal" else pat, "-m", "100000", check=False).stdout))],
                    verify=lambda s, vb=vb, check=check: check(_grep_files_vepo(vb["o"])),
                    teardown=(lambda s: None) if warm else wait_for_background_build,
                    note="index directory deleted before each iteration" if not warm else "index built before timing",
                    cache="" if warm else "cold tool cache",
                ))
    return cases


def scenario_combine(E: Env) -> list[Case]:
    """Combine two lines of work that edit different declarations of the same file."""
    fx = E.fx
    want = E.expected(fx.edit_a, fx.edit_b)
    path = fx.edit_a.path
    cases = []

    if E.wants("git"):
        g = E.copy("combine-git")
        _prepare_two_lines_git(E, g)
        box = {}
        cases.append(Case(
            "combine", "git merge-tree (no checkout)", setup=lambda: {},
            steps=lambda s: [Step("merge-tree", fn=lambda: box.__setitem__("t", sh(["git", "merge-tree", "--write-tree", "line-a", "line-b"], g, E.env, check=False)))],
            verify=lambda s: None if box["t"].returncode == 0 and E.git(g, "show", f"{box['t'].stdout.split()[0]}:{path}").stdout == want else "conflict or wrong content",
            teardown=lambda s: None,
        ))
        box2 = {}

        def keep_steps(s):
            def commit_and_branch():
                tree = sh(["git", "merge-tree", "--write-tree", "line-a", "line-b"], g, E.env).stdout.split()[0]
                box2["c"] = sh(["git", *GIT_ID, "commit-tree", tree, "-p", "line-a", "-p", "line-b", "-m", "combine"], g, E.env).stdout.strip()
            return [
                Step("merge-tree + commit-tree", fn=commit_and_branch),
                Step("branch", fn=lambda: sh(["git", "branch", "-f", "ab", box2["c"]], g, E.env)),
            ]

        cases.append(Case(
            "combine", "git merge-tree + commit-tree + branch", setup=lambda: {},
            steps=keep_steps,
            verify=lambda s: None if E.git(g, "show", f"ab:{path}").stdout == want else "content",
            teardown=lambda s: E.git(g, "branch", "-qD", "ab"),
            note="same output as `vepo compose --as`: a named, reusable result",
        ))
        cases.append(Case(
            "combine", "git merge (single checkout)",
            setup=lambda: (E.git(g, "switch", "-q", "-c", "m", "line-a"), {})[1],
            steps=lambda s: [Step("merge", ["git", *GIT_ID, "merge", "-q", "--no-edit", "line-b"], g, E.env)],
            verify=lambda s: None if (g / path).read_text() == want else "content",
            teardown=lambda s: (E.git(g, "switch", "-q", "main"), E.git(g, "branch", "-qD", "m")),
        ))
    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("combine-jj")
        _prepare_two_lines_git(E, j)
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        cases.append(Case(
            "combine", "jj new A B", setup=lambda: {},
            steps=lambda s: [Step("jj new", ["jj", "new", "line-a", "line-b"], j, E.env)],
            verify=lambda s: None if (j / path).read_text() == want else "content",
            teardown=lambda s: (sh(["jj", "abandon", "@"], j, E.env), sh(["jj", "new", "main"], j, E.env)),
        ))
    if E.wants("vepo"):
        v = E.copy("combine-vepo")
        _prepare_two_lines_vepo(E, v)
        cases.append(Case(
            "combine", "vepo compose", setup=lambda: {},
            steps=lambda s: [Step("compose", [E.vepo, "compose", "line-a", "line-b", "--as", "ab", "--fail-on-conflict"], v, E.env)],
            verify=lambda s: None if E.v(v, "read", "ab", path).stdout == want else "content",
            teardown=lambda s: E.v(v, "drop", "ab"),
        ))
    return cases


def scenario_land(E: Env) -> list[Case]:
    """Put a recorded one-edit line of work onto main."""
    ea = E.fx.edit_a
    want = E.expected(ea)
    cases = []
    if E.wants("git"):
        g = E.copy("land-git")
        base = E.git(g, "rev-parse", "HEAD").stdout.strip()

        def g_setup():
            E.git(g, "switch", "-q", "-c", "line")
            E.apply(g, ea)
            E.git(g, "commit", "-qam", "line")
            return {}

        cases.append(Case(
            "land", "git switch + merge --ff-only", setup=g_setup,
            steps=lambda s: [
                Step("switch main", ["git", "switch", "-q", "main"], g, E.env),
                Step("merge", ["git", "merge", "-q", "--ff-only", "line"], g, E.env),
            ],
            verify=lambda s: None if E.git(g, "show", f"HEAD:{ea.path}").stdout == want and (g / ea.path).read_text() == want else "content",
            teardown=lambda s: (E.git(g, "reset", "-q", "--hard", base), E.git(g, "branch", "-qD", "line")),
        ))
    if E.wants("vepo"):
        v = E.copy("land-vepo")
        E.v(v, "init")
        vbase = E.git(v, "rev-parse", "HEAD").stdout.strip()

        def v_setup():
            E.v(v, "new", "line", "--force")
            E.v(v, "edit", "line", ea.path, "--replace", ea.old, "--with", ea.new)
            return {}

        cases.append(Case(
            "land", "vepo land", setup=v_setup,
            steps=lambda s: [Step("land", [E.vepo, "land", "line", "--delete"], v, E.env)],
            verify=lambda s: None if E.git(v, "show", f"HEAD:{ea.path}").stdout == want and (v / ea.path).read_text() == want else "content",
            teardown=lambda s: E.git(v, "reset", "-q", "--hard", vbase),
        ))
    return cases


def scenario_lockfile_switch(E: Env) -> list[Case]:
    """Line B drops a dev dependency (different package.json + pnpm-lock.yaml). Switch to B and
    test, then back to main and test. Correct only if the dependency resolves on main and does
    not on B, i.e. the installed packages match each lockfile."""
    fx = E.fx
    if not (fx.test and fx.drop_dev_dep):
        return []
    dep = fx.drop_dev_dep
    resolve = ["node", "-e", f"require.resolve('{dep}/package.json')"]

    def make_line_b(root: Path) -> tuple[str, str]:
        pkg = json.loads((root / "package.json").read_text())
        pkg["devDependencies"].pop(dep)
        (root / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
        sh(["pnpm", "install", "--prefer-offline", "--lockfile-only", "--config.confirmModulesPurge=false"], root, E.env)
        return (root / "package.json").read_text(), (root / "pnpm-lock.yaml").read_text()

    def expect(root: Path, present: bool) -> str | None:
        ok = sh(resolve, root, E.env, check=False).returncode == 0
        return None if ok == present else f"{dep} {'missing' if present else 'still installed'} in {root.name}"

    install = ["pnpm", "install", "--offline", "--frozen-lockfile", "--config.confirmModulesPurge=false"]
    cases = []

    if E.wants("git"):
        g = E.copy("lock-git")
        E.git(g, "switch", "-q", "-c", "line-b")
        make_line_b(g)
        E.git(g, "commit", "-qam", "drop dep")
        E.git(g, "switch", "-q", "main")
        state = {}

        def g_steps(s):
            def check_b():
                state["b"] = expect(g, False)

            return [
                Step("switch B", ["git", "switch", "-q", "line-b"], g, E.env),
                Step("install B", install, g, E.env),
                Step("check B", fn=check_b),
                Step("test B", fx.test, g, E.test_env),
                Step("switch main", ["git", "switch", "-q", "main"], g, E.env),
                Step("install main", install, g, E.env),
                Step("test main", fx.test, g, E.test_env),
            ]

        cases.append(Case(
            "lockfile switch+test", "git (single checkout) + pnpm install", setup=lambda: {}, steps=g_steps,
            verify=lambda s: state.get("b") or expect(g, True),
            teardown=lambda s: None,
            note="`pnpm install --offline --frozen-lockfile` after each switch",
        ))

    if E.wants("worktree"):
        w = E.copy("lock-worktree")
        E.git(w, "switch", "-q", "-c", "line-b")
        make_line_b(w)
        E.git(w, "commit", "-qam", "drop dep")
        E.git(w, "switch", "-q", "main")
        wt_b = E.work / "lock-worktree" / "wt-b"
        E.git(w, "worktree", "add", "-q", str(wt_b), "line-b")
        sh(install, wt_b, E.env)
        cases.append(Case(
            "lockfile switch+test", "git worktree (already open)", setup=lambda: {},
            steps=lambda s: [Step("test B", fx.test, wt_b, E.test_env), Step("test main", fx.test, w, E.test_env)],
            verify=lambda s: expect(wt_b, False) or expect(w, True),
            teardown=lambda s: None,
            note="line B's worktree and its install created before timing",
        ))

    if E.wants("vepo"):
        v = E.copy("lock-vepo")
        E.v(v, "init")
        tmp_b = E.work / "lock-vepo-b"
        clone_tree(v, tmp_b)
        pkg_b, lock_b = make_line_b(tmp_b)
        E.v(v, "new", "line-b")
        for rel, text in (("package.json", pkg_b), ("pnpm-lock.yaml", lock_b)):
            f = E.work / f"lock-{rel}"
            f.write_text(text)
            E.v(v, "edit", "line-b", rel, "--file", str(f))
        E.v(v, "new", "line-a")
        cases.append(Case(
            "lockfile switch+test", "vepo run", setup=lambda: {},
            steps=lambda s: [
                Step("run B", [E.vepo, "run", "line-b", "--no-capture", "--", *fx.test], v, E.test_env),
                Step("run main", [E.vepo, "run", "line-a", "--no-capture", "--", *fx.test], v, E.test_env),
            ],
            verify=lambda s: (
                None
                if sh([E.vepo, "run", "line-b", "--no-capture", "--", *resolve], v, E.env, check=False).returncode != 0
                and sh([E.vepo, "run", "line-a", "--no-capture", "--", *resolve], v, E.env, check=False).returncode == 0
                else "dependencies do not match each line's lockfile"
            ),
            teardown=lambda s: None,
        ))
        slots = {}

        def slot_setup():
            for n in ("line-a", "line-b"):
                if n not in slots:
                    slots[n] = Path(E.v(v, "slot", "create", n).stdout.strip())
            return {}

        cases.append(Case(
            "lockfile switch+test", "vepo slot (already open)", setup=slot_setup,
            steps=lambda s: [
                Step("test B", fx.test, slots["line-b"], E.test_env),
                Step("test main", fx.test, slots["line-a"], E.test_env),
            ],
            verify=lambda s: expect(slots["line-b"], False) or expect(slots["line-a"], True),
            teardown=lambda s: None,
            note="slots (with each line's dependencies) created before timing",
        ))
    return cases


# --------------------------------------------------------------------------- everyday commands
#
# The commands developers run hundreds of times a day, against plain Git, the best-tuned Git
# (GOAL.md, "Rules for proof"), jj and vepo:
#
#   everyday-changed  see what changed: status and diff; clean, with edited files, and cold
#   everyday-history  history of one path: log -- <dir>, log -1 -- <file>, blame
#   everyday-record   record work: add + commit of 10 edited files / vepo edit + land
#   everyday-slot     plain Git inside an open vepo Slot against a plain worktree
#
# `--scenarios everyday` runs all four.

# Comment prefix per file type, so an appended line leaves the file's syntax alone.
EVERYDAY_COMMENT = {
    ".c": "// ", ".h": "// ", ".cc": "// ", ".cpp": "// ", ".S": "// ", ".ts": "// ", ".tsx": "// ",
    ".js": "// ", ".mjs": "// ", ".rs": "// ", ".go": "// ", ".java": "// ", ".py": "# ", ".sh": "# ",
    ".toml": "# ", ".yml": "# ", ".yaml": "# ", ".cfg": "# ", ".md": "", ".rst": "", ".txt": "",
}


def everyday_edits(E: Env, n: int) -> list[tuple[str, bytes, bytes]]:
    """A deterministic set of up to `n` one-line edits: (path, old bytes, new bytes).

    Files are taken at an even stride through `git ls-files` (already sorted), from the fixture's
    sparse directory when it has one, so a sparse checkout of that directory sees the same edits.
    Each edit appends one comment line, so the file size changes and no tool can miss it."""
    scope = [E.fx.sparse_dir] if E.fx.sparse_dir else []
    listed = sh(["git", "ls-files", "-z", "--", *scope], E.pristine).stdout.split("\0")
    cand = [f for f in listed if f and Path(f).suffix in EVERYDAY_COMMENT]
    stride = max(1, len(cand) // n)
    out, used = [], set()
    for k in range(n):
        for f in cand[k * stride : (k + 1) * stride if k < n - 1 else len(cand)]:
            p = E.pristine / f
            if f in used or p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size < 1_000_000:
                continue
            old = p.read_bytes()
            try:
                old.decode("utf-8")
            except UnicodeDecodeError:
                continue
            if not old.endswith(b"\n") or b"\r" in old:
                continue
            used.add(f)
            out.append((f, old, old + (EVERYDAY_COMMENT[p.suffix] + "vepo-bench everyday edit\n").encode()))
            break
    if not out:
        raise RuntimeError(f"{E.fx.name}: no editable text files found for the everyday scenarios")
    return out


def write_edits(root: Path, edits: list[tuple[str, bytes, bytes]], dirty: bool) -> None:
    for path, old, new in edits:
        (root / path).write_bytes(new if dirty else old)


def vepo_batch_file(E: Env, name: str, edits: list[tuple[str, bytes, bytes]]) -> Path:
    """The same edits as a `vepo edit --batch` file (whole-file contents)."""
    f = E.work / name
    f.write_text(json.dumps([{"path": p, "content": new.decode("utf-8")} for p, _, new in edits]))
    return f


_FSMONITOR_KIND: str | None = None


def fsmonitor_hook() -> Path | None:
    """Git's own Watchman hook (`fsmonitor-watchman.sample`, hook version 2), shipped in its templates."""
    exec_path = Path(subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip())
    for base in (exec_path / "../../share", exec_path / "../share", Path("/usr/share"), Path("/usr/local/share")):
        hook = (base / "git-core/templates/hooks/fsmonitor-watchman.sample").resolve()
        if hook.is_file():
            return hook
    return None


def install_fsmonitor_hook(dst: Path) -> None:
    """Copy Git's hook, pointing its three `watchman` invocations at the server named by
    $WATCHMAN_SOCK. Without this the hook talks to the user's default Watchman server: the
    Watchman CLI (4.9 at least) ignores that variable, so the benchmark could neither isolate
    nor restart the server Git was really using."""
    text = fsmonitor_hook().read_text()
    patched = (
        text.replace("'watchman -j --no-pretty'", '"watchman --sockname=$ENV{WATCHMAN_SOCK} -j --no-pretty"')
        .replace("qx/watchman clock ", "qx/watchman --sockname=$ENV{WATCHMAN_SOCK} clock ")
        .replace("qx/watchman watch ", "qx/watchman --sockname=$ENV{WATCHMAN_SOCK} watch ")
    )
    if patched.count("--sockname=$ENV{WATCHMAN_SOCK}") != 3:
        raise RuntimeError("unexpected fsmonitor-watchman.sample: could not point it at a private Watchman server")
    dst.write_text(patched)
    dst.chmod(0o755)


def fsmonitor_kind(repo: Path) -> str:
    """Which file-system monitor tuned Git uses on this machine:

    * `builtin`: `git fsmonitor--daemon` (macOS and Windows builds of Git);
    * `watchman`: Watchman through Git's fsmonitor hook, where the builtin daemon does not exist
      (Linux);
    * `none`: neither is available. The tuned row then has every other setting but no monitor."""
    global _FSMONITOR_KIND
    if _FSMONITOR_KIND is None:
        p = subprocess.run(["git", "fsmonitor--daemon", "status"], cwd=repo, capture_output=True, text=True)
        if "not supported" not in p.stderr and "is not a git command" not in p.stderr:
            _FSMONITOR_KIND = "builtin"
        elif shutil.which("watchman") and shutil.which("perl") and fsmonitor_hook():
            _FSMONITOR_KIND = "watchman"
        else:
            _FSMONITOR_KIND = "none"
    return _FSMONITOR_KIND


class Watchman:
    """A private Watchman server for one working copy, so the benchmark never touches the user's
    own Watchman state and one tool's restart cannot make another tool cold."""

    def __init__(self, env: dict):
        # Unix socket paths are limited to about 100 bytes, so keep this out of the work directory.
        self.dir = Path(tempfile.mkdtemp(prefix="vb-wm-"))
        self.sock = self.dir / "sock"
        self.env = dict(env, WATCHMAN_SOCK=str(self.sock))
        self.start()

    def _run(self, args: list[str], stdin: str | None = None, check: bool = True) -> str:
        argv = ["watchman", f"--sockname={self.sock}", f"--logfile={self.dir / 'log'}",
                f"--statefile={self.dir / 'state'}", f"--pidfile={self.dir / 'pid'}", "--no-pretty", *args]
        p = subprocess.run(argv, cwd=self.dir, env=self.env, input=stdin, capture_output=True, text=True)
        if check and (p.returncode != 0 or '"error"' in p.stdout):
            raise RuntimeError(f"watchman {' '.join(args)} failed: {(p.stdout + p.stderr)[-400:]}")
        return p.stdout

    def start(self) -> None:
        self._run(["version"])  # the client starts the server on first use

    def stop(self) -> None:
        pid = None
        try:
            pid = int((self.dir / "pid").read_text().strip())
        except (OSError, ValueError):
            pass
        self._run(["--no-spawn", "shutdown-server"], check=False)
        deadline = time.time() + 30
        while pid and time.time() < deadline:
            try:
                os.kill(pid, 0)
            except OSError:
                break
            time.sleep(0.02)
        for name in ("state", "sock"):
            (self.dir / name).unlink(missing_ok=True)

    def restart(self) -> None:
        """Forget everything: the next query gets a fresh instance and the tool must rescan."""
        self.stop()
        self.start()

    def sync(self, root: Path) -> None:
        """Block until Watchman has crawled `root` and seen every change made so far."""
        self._run(["watch-project", str(root)])
        self._run(["-j"], stdin=json.dumps(["clock", str(root), {"sync_timeout": 600_000}]))

    def close(self) -> None:
        self.stop()
        shutil.rmtree(self.dir, ignore_errors=True)


# What "tuned Git" means here: the settings `scalar register` applies that affect local commands,
# set by hand so the benchmark does not register background maintenance (cron, systemd or launchd)
# on the machine it runs on. `index.sparse` is added only in the sparse-checkout rows.
TUNED_GIT_CONFIG = {
    "feature.manyFiles": "true",  # index version 4, index.skipHash, untracked cache
    "core.untrackedCache": "true",
    "index.version": "4",
    "index.threads": "true",
    "core.preloadIndex": "true",
    "core.commitGraph": "true",
    "commitGraph.readChangedPaths": "true",
    "core.multiPackIndex": "true",
    "pack.useSparse": "true",
    "status.aheadBehind": "false",
    "gc.auto": "0",
}


def fsmonitor_trace_problem(kind: str, trace: str) -> str | None:
    """Whether a `git status` run with GIT_TRACE_FSMONITOR=1 got its answer from the monitor.
    The hook path traces `fsmonitor process '<hook>' returned success|failure`. The builtin
    daemon's path traces no result line, but the token Git read or wrote starts with
    `builtin:`; Git writes an empty token after a failed query, and drops the extension
    (`remove fsmonitor`) when it is not using a monitor at all."""
    if "returned failure" in trace or "write fsmonitor extension successful ''" in trace:
        return "the monitor query failed"
    if "remove fsmonitor" in trace or "refresh fsmonitor" not in trace:
        return "Git did not use the monitor"
    if kind == "watchman" and "returned success" not in trace:
        return "no successful hook query in the trace"
    if kind == "builtin" and "fsmonitor extension successful 'builtin:" not in trace:
        return "no builtin daemon token in the trace"
    return None


class TunedGit:
    """One working copy under the best-tuned Git configuration, with its file-system monitor."""

    def __init__(self, E: Env, repo: Path, commit_graph: bool = True, prepare: bool = True):
        self.E, self.repo = E, repo
        self.kind = fsmonitor_kind(repo)
        self.wm = Watchman(E.env) if self.kind == "watchman" else None
        self.env = self.wm.env if self.wm else dict(E.env)
        E.cleanups.append(self.close)
        for key, value in TUNED_GIT_CONFIG.items():
            self.git("config", key, value)
        if self.kind == "builtin":
            self.git("config", "core.fsmonitor", "true")
        elif self.kind == "watchman":
            hook = E.work / "fsmonitor-watchman"
            install_fsmonitor_hook(hook)
            self.git("config", "core.fsmonitor", str(hook))
            self.git("config", "core.fsmonitorHookVersion", "2")
        if commit_graph:
            self.git("commit-graph", "write", "--reachable", "--changed-paths")
        if prepare:
            self.prepare(repo)

    def git(self, *args: str, cwd: Path | None = None, check: bool = True, env_extra: dict | None = None):
        return sh(["git", *args], cwd or self.repo, dict(self.env, **(env_extra or {})), check=check)

    def prepare(self, root: Path) -> None:
        """Rewrite the index of `root` (the repo or one of its worktrees) under the tuned settings."""
        self.git("update-index", "--index-version", "4", cwd=root)
        self.git("update-index", "--untracked-cache", cwd=root)
        self.sync(root)
        self.git("status", cwd=root)

    def sync(self, root: Path | None = None) -> None:
        """Wait until the monitor has caught up with the working copy."""
        root = root or self.repo
        if self.wm:
            self.wm.sync(root)
        elif self.kind == "builtin":
            if self.git("fsmonitor--daemon", "status", cwd=root, check=False).returncode != 0:
                self.git("fsmonitor--daemon", "start", cwd=root)

    def restart(self, root: Path | None = None) -> None:
        """Cold monitor: the next Git command has no usable token and scans the whole tree. The
        builtin daemon is started again by that command; Watchman by the hook's first query."""
        if self.wm:
            self.wm.restart()
        elif self.kind == "builtin":
            self.git("fsmonitor--daemon", "stop", cwd=root or self.repo, check=False)

    def close(self) -> None:
        if self.wm:
            self.wm.close()
        elif self.kind == "builtin":
            roots = [l.split(" ", 1)[1] for l in self.git("worktree", "list", "--porcelain", check=False).stdout.splitlines()
                     if l.startswith("worktree ")]
            for root in roots or [str(self.repo)]:
                self.git("fsmonitor--daemon", "stop", cwd=Path(root), check=False)

    @property
    def label(self) -> str:
        return {"builtin": "builtin fsmonitor daemon", "watchman": "Watchman via Git's fsmonitor hook",
                "none": "no fsmonitor available"}[self.kind]

    def tool(self, extra: str = "") -> str:
        """Row label. Without a monitor the row says so: it is never plain `git (tuned)`."""
        parts = ["tuned"] + ([extra] if extra else []) + (["no fsmonitor"] if self.kind == "none" else [])
        return f"git ({', '.join(parts)})"

    def verify(self, root: Path | None = None) -> None:
        """Raise unless the monitor is really answering Git for `root`, so a tuned row never runs
        silently untuned (Git falls back to a full scan when its monitor fails). Called untimed,
        after settling, before every timed tuned command."""
        root = root or self.repo
        if self.kind == "none":
            return  # labelled `no fsmonitor`; render_bench.py refuses it as proof
        if self.kind == "builtin":
            st = self.git("fsmonitor--daemon", "status", cwd=root, check=False)
            if st.returncode != 0:
                raise RuntimeError(f"fsmonitor daemon not running for {root}: {(st.stdout + st.stderr).strip()[-200:]}")
        else:
            roots = json.loads(self.wm._run(["watch-list"])).get("roots", [])
            real = Path(root).resolve()
            if not any(real == Path(r).resolve() or Path(r).resolve() in real.parents for r in roots):
                raise RuntimeError(f"Watchman is not watching {root} (watching: {roots})")
        trace = self.git("status", cwd=root, env_extra={"GIT_TRACE_FSMONITOR": "1"}).stderr
        why = fsmonitor_trace_problem(self.kind, trace)
        if why:
            raise RuntimeError(f"fsmonitor did not answer for {root}: {why}")


def _git_status_check(out: str, want: set[str]) -> str | None:
    if "Untracked files:" in out or re.search(r"^\t(?:new file|deleted|renamed|typechange):", out, re.M):
        return "expected only modifications"
    if ("nothing to commit, working tree clean" in out) != (not want):
        return "wrong Git working tree state"
    return _same_paths(set(re.findall(r"^\tmodified:\s+(.+)$", out, re.M)), want)


def _jj_status_check(out: str, want: set[str], phantom: set[str]) -> str | None:
    if re.search(r"^[ADRC] ", out, re.M):
        return "expected only modifications"
    if ("The working copy has no changes." in out) != (not (want or phantom)):
        return "wrong jj working copy state"
    return _same_paths(_jj_status_paths(out) - phantom, want)


def _jj_status_paths(out: str) -> set[str]:
    return set(re.findall(r"^[MADRC] (.+)$", out, re.M))


def _vepo_status_check(out: str, stat: str, want: set[str]) -> str | None:
    """Match the timed summary to an untimed path census of the same revision."""
    row = re.findall(r"^ +work +(\w+) +\((\d+) ops\)$", out, re.M)
    header = re.match(r"Delta (\w+) \((\d+) ops, 0 conflicts\):\n", stat)
    if not header or row != [header.groups()]:
        return "wrong work revision, operation count or conflict state"
    counts = re.findall(r"^  (.+?) +\| (\d+) op\(s\)$", stat, re.M)
    if (len(counts) != len(want) or sum(int(n) for _, n in counts) != int(header[2])
            or any(int(n) == 0 for _, n in counts)):
        return "inconsistent path or operation counts"
    return _same_paths({path for path, _ in counts}, want)


def _check_append_diff(out: str, want: set[str], edits, *, vepo=False, phantom=frozenset()) -> str | None:
    """Check the timed patch, including the exact appended line and hunk location.

    These fixtures always append one line to a nonempty LF-terminated text file.
    Git and jj --git emit Git headers. Vepo emits a Delta summary and unified hunks.
    """
    if vepo:
        lines = out.split("\n")
        header = re.fullmatch(r"Delta \w+ \((\d+) ops, 0 conflicts\):", lines[0])
        if not header:
            return "missing or conflicted Delta"
        count = int(header[1])
        if bool(count) != bool(want) or len(lines) < count + 1 or any(
            not line.startswith("  [T") for line in lines[1:count + 1]
        ):
            return "wrong Delta operations"
        out = "\n".join(lines[count + 1:]).lstrip("\n")
    if not out:
        return _same_paths(set(), want)

    start = r"^--- a/" if vepo else r"^diff --git a/"
    sections = re.split(start, out, flags=re.M)
    if sections[0]:
        return "unexpected diff output"
    expected = {path: (old, new) for path, old, new in edits}
    seen = set()
    for section in sections[1:]:
        first, _, body = section.partition("\n")
        path = first if vepo else first.partition(" b/")[0]
        if path in phantom and path not in want:
            continue
        if path not in want or path in seen:
            return f"unexpected or duplicate diff for {path}"
        seen.add(path)
        if not vepo:
            index, _, body = body.partition("\n")
            if first != f"{path} b/{path}" or not index.startswith("index ") or not body.startswith(f"--- a/{path}\n"):
                return f"wrong Git diff metadata for {path}"
            body = body.partition("\n")[2]
        target, _, body = body.partition("\n")
        hunk, _, body = body.partition("\n")
        span = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@.*", hunk)
        if target != f"+++ b/{path}" or not span:
            return f"wrong diff header for {path}"
        old, new = expected[path]
        start_old, n_old, start_new, n_new = (int(v or 1) for v in span.groups())
        if start_old != start_new or n_new != n_old + 1 or start_old + n_old != old.count(b"\n") + 1:
            return f"wrong diff range for {path}"
        context = old.decode().rsplit("\n", n_old + 1)[-n_old - 1:-1]
        patch = "".join(f" {line}\n" for line in context) + "+" + new[len(old):].decode()
        if body != patch and not (vepo and body == patch + "\n"):
            return f"wrong diff contents for {path}"
    return _same_paths(seen, want)


def _same_paths(got: set[str], want: set[str]) -> str | None:
    if got == want:
        return None
    return f"changed paths differ: missing={sorted(want - got)[:3]} extra={sorted(got - want)[:3]}"


@dataclass
class Lane:
    """One tool's working copy in the status/diff scenarios."""

    tool: str
    status: Callable[[], str]  # timed; returns the command's output
    diff: Callable[[], str]  # timed
    check_status: Callable[[str, set[str]], str | None]
    check_diff: Callable[[str, set[str]], str | None]
    set_dirty: Callable[[bool], None]  # untimed: apply or revert the edits
    settle: Callable[[], None]  # untimed: monitor in sync, then the tool's own status once (warm)
    chill: Callable[[], None]  # untimed: what "cold" means for this tool
    notes: dict[str, str] = field(default_factory=dict)  # per state: clean, edited, cold
    dirty: bool = False

    def enter(self, state: str) -> None:
        want_dirty = state == "edited"
        if self.dirty != want_dirty:
            self.set_dirty(want_dirty)
            self.dirty = want_dirty
            # Git compares whole-second mtimes unless built with USE_NSEC: a file written in the
            # same second as the index is "racily clean" and gets re-hashed by every later
            # command. Let the second pass so the settling commands below leave a steady state.
            time.sleep(1.1)
        self.settle()
        if state == "cold":
            self.chill()


def lane_cases(prefix: str, lanes: list[Lane], states: list[str], n_edits: int, want: set[str]) -> list[Case]:
    """status and diff for every lane in every state. States are the outer loop, so each working
    copy changes state once per iteration instead of before every command."""
    cases = []
    label = {"clean": "clean", "edited": f"{n_edits} edited", "cold": "cold"}
    for state in states:
        for op in ("status", "diff"):
            for lane in lanes:
                box: dict = {}
                run = lane.status if op == "status" else lane.diff
                check = lane.check_status if op == "status" else lane.check_diff
                cases.append(Case(
                    f"{prefix}{op}: {label[state]}", lane.tool,
                    setup=lambda lane=lane, state=state: (lane.enter(state), {})[1],
                    steps=lambda s, run=run, box=box, op=op: [Step(op, fn=lambda: box.__setitem__("o", run()))],
                    verify=lambda s, box=box, check=check, state=state: check(box["o"], want if state == "edited" else set()),
                    teardown=lambda s: None,
                    note=lane.notes.get(state, ""),
                ))
    return cases


def git_lane(tool: str, root: Path, env: dict, edits, notes: dict[str, str], tuned: TunedGit | None = None) -> Lane:
    run = lambda *args: sh(["git", *args], root, env).stdout  # noqa: E731

    def settle():
        if tuned:
            tuned.sync(root)
        run("status")
        run("status")
        if tuned:
            tuned.verify(root)

    return Lane(
        tool,
        status=lambda: run("status"),
        diff=lambda: run("diff"),
        check_status=_git_status_check,
        check_diff=lambda out, want: _check_append_diff(out, want, edits),
        set_dirty=lambda dirty: write_edits(root, edits, dirty),
        settle=settle,
        chill=(lambda: tuned.restart(root)) if tuned else (lambda: None),
        notes=notes,
    )


def jj_phantom_paths(root: Path, env: dict) -> set[str]:
    """Paths jj reports as modified in a checkout Git considers clean. jj does not apply Git's
    end-of-line attributes, so a file Git checked out with converted line endings looks edited
    to it. They are left out of the path comparison and named in the row's note."""
    return _jj_status_paths(sh(["jj", "status"], root, env).stdout)


def jj_lane(tool: str, root: Path, env: dict, edits, notes: dict[str, str], wm: Watchman | None = None) -> Lane:
    run = lambda *args: sh(["jj", *args], root, env).stdout  # noqa: E731
    notes = {state: text + "; diff uses jj diff --git for patch validation" for state, text in notes.items()}
    phantom = jj_phantom_paths(root, env)
    if phantom:
        extra = f"; ignores {len(phantom)} path(s) jj shows as modified in a clean checkout (Git end-of-line attributes)"
        notes = {state: text + extra for state, text in notes.items()}

    def settle():
        if wm:
            wm.sync(root)
        run("status")  # snapshots the working copy
        run("status")

    return Lane(
        tool,
        status=lambda: run("status"),
        diff=lambda: run("diff", "--git"),
        check_status=lambda out, want: _jj_status_check(out, want, phantom),
        check_diff=lambda out, want: _check_append_diff(out, want, edits, phantom=phantom),
        set_dirty=lambda dirty: write_edits(root, edits, dirty),
        settle=settle,
        chill=wm.restart if wm else (lambda: None),
        notes=notes,
    )


NO_DAEMON = "no daemon or cache to start: the same work as the clean state"


def everyday_tuned_lanes(E: Env, edits, lanes: list[Lane]) -> None:
    """The tuned-Git lanes of everyday-changed: whole tree, and a sparse cone where the fixture has one."""
    fx = E.fx
    t = E.copy("git-tuned")
    tuned = TunedGit(E, t)
    lanes.append(git_lane(tuned.tool(), t, tuned.env, edits, {
        "clean": f"{tuned.label}, untracked cache, index v4: asks the monitor what changed since the last command",
        "edited": f"{tuned.label}: stats only the paths the monitor reports",
        "cold": "monitor restarted with no state: the monitor crawls the tree and Git falls back to a full scan",
    }, tuned))

    if fx.sparse_dir:
        # Sparse checkout applies when you work in one directory. The edits are all inside it.
        sp = E.work / "git-tuned" / "sparse-wt"
        tuned.git("worktree", "add", "-q", "--no-checkout", "--detach", str(sp), "main")
        sparse = TunedGit(E, t, commit_graph=False, prepare=False)  # its own monitor for this worktree
        sparse.git("sparse-checkout", "set", "--cone", "--sparse-index", fx.sparse_dir, cwd=sp)
        sparse.git("checkout", "-q", cwd=sp)
        sparse.prepare(sp)
        lanes.append(git_lane(sparse.tool(f"sparse: {fx.sparse_dir}/"), sp, sparse.env, edits, {
            "clean": f"cone-mode sparse checkout of {fx.sparse_dir}/ only, sparse index, {sparse.label}",
            "edited": f"cone-mode sparse checkout of {fx.sparse_dir}/ only (not the whole tree)",
            "cold": "monitor restarted with no state; only the sparse cone is on disk",
        }, sparse))


def scenario_everyday_changed(E: Env) -> list[Case]:
    """See what changed: `status` and `diff` with a clean tree, with edited files, and cold."""
    fx = E.fx
    edits = everyday_edits(E, 100)
    want = {p for p, _, _ in edits}
    lanes: list[Lane] = []

    if E.wants("git"):
        g = E.copy("git")
        lanes.append(git_lane("git (single checkout)", g, E.env, edits, {
            "clean": "defaults: lstat of every tracked file, readdir of every directory",
            "edited": "defaults: full scan, then diff of the edited files",
            "cold": NO_DAEMON,
        }))

    if E.wants("git-tuned"):
        everyday_tuned_lanes(E, edits, lanes)

    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("jj")
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        sh(["jj", "status"], j, E.env)
        lanes.append(jj_lane("jj", j, E.env, edits, {
            "clean": "defaults: snapshots the working copy (stat of every tracked file) on every command",
            "edited": "defaults: snapshot, then diff of the edited files",
            "cold": NO_DAEMON,
        }))
        if shutil.which("watchman") and not fx.lean:
            jw = E.copy("jj-watchman")
            wm = Watchman(E.env)
            E.cleanups.append(wm.close)
            cfg = E.work / "jj-watchman-config.toml"
            cfg.write_text((E.work / "jj-config.toml").read_text() + '[fsmonitor]\nbackend = "watchman"\n')
            jw_env = dict(wm.env, JJ_CONFIG=str(cfg))
            sh(["jj", "git", "init", "--colocate"], jw, jw_env)
            sh(["jj", "status"], jw, jw_env)
            lanes.append(jj_lane("jj (watchman)", jw, jw_env, edits, {
                "clean": "fsmonitor.backend = watchman: snapshots only the paths Watchman reports",
                "edited": "fsmonitor.backend = watchman",
                "cold": "Watchman restarted with no state: full crawl and full snapshot",
            }, wm))

    if E.wants("vepo"):
        v = E.copy("vepo")
        E.v(v, "init")
        E.v(v, "new", "work")
        batch = vepo_batch_file(E, "everyday-batch.json", edits)
        vrun = lambda *args: sh([E.vepo, *args], v, E.env).stdout  # noqa: E731

        def v_dirty(dirty: bool) -> None:
            E.v(v, "new", "work", "--force")
            if dirty:
                E.v(v, "edit", "work", "--batch", str(batch))

        lanes.append(Lane(
            "vepo",
            status=lambda: vrun("status"),
            diff=lambda: vrun("diff", "work"),
            check_status=lambda out, want: _vepo_status_check(out, vrun("diff", "work", "--stat"), want),
            check_diff=lambda out, want: _check_append_diff(out, want, edits, vepo=True),
            set_dirty=v_dirty,
            settle=lambda: vrun("status"),
            chill=lambda: None,
            notes={
                "clean": "reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths",
                "edited": "status summarizes a Delta; its paths are verified separately (untimed) using `vepo diff --stat`",
                "cold": NO_DAEMON,
            },
        ))
    return lane_cases("", lanes, ["clean", "edited", "cold"], len(edits), want)


def ensure_history(fx: Fixture, repo: Path, env: dict) -> None:
    """Deepen `repo`, a copy of the fixture, to `fx.history_depth` of its HEAD. The cached
    pristine fixture stays as it is, so no other scenario sees the extra history."""
    if fx.history_depth > 1:
        # The upstream commit: the fixture's HEAD may carry harness commits origin does not have.
        upstream = (fixture_base(repo) or {}).get("commit") or fx.commit
        upstream = upstream or sh(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
        sh(["git", "fetch", "-q", "--depth", str(fx.history_depth), "origin", upstream], repo, env)


def make_history_complete(repo: Path, env: dict) -> int:
    """Turn a shallow copy into a complete repository with the same trees.

    Git ignores the commit-graph, and with it the changed-path Bloom filters, in a shallow
    repository, so tuned Git could not be measured on a shallow fixture. This rewrites the commit
    objects only: parents beyond the shallow boundary are dropped, every tree and blob is reused.
    Commit ids change, and they change the same way on every machine. Returns the commit count."""
    revs = sh(["git", "rev-list", "--topo-order", "--reverse", "HEAD"], repo, env).stdout.split()
    cat = subprocess.Popen(["git", "cat-file", "--batch"], cwd=repo, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    imp = subprocess.Popen(["git", "fast-import", "--quiet", "--done", "--date-format=raw-permissive"],
                           cwd=repo, env=env, stdin=subprocess.PIPE)
    marks: dict[bytes, int] = {}
    for i, oid in enumerate(revs, 1):
        cat.stdin.write(oid.encode() + b"\n")
        cat.stdin.flush()
        size = int(cat.stdout.readline().split()[2])
        raw = cat.stdout.read(size + 1)[:-1]
        head, _, message = raw.partition(b"\n\n")
        tree, parents, author, committer = b"", [], b"", b""
        for line in head.split(b"\n"):
            key, _, value = line.partition(b" ")
            if key == b"tree":
                tree = value
            elif key == b"parent" and value in marks:
                parents.append(marks[value])
            elif key == b"author":
                author = value
            elif key == b"committer":
                committer = value
        marks[oid.encode()] = i
        # A root commit, or one at the shallow boundary, has no parent left: `reset` keeps
        # fast-import from parenting it on the previous commit of this branch.
        out = [] if parents else [b"reset refs/heads/bench-complete"]
        out += [b"commit refs/heads/bench-complete", b"mark :%d" % i, b"author " + author, b"committer " + committer,
                b"data %d" % len(message), message]
        if parents:
            out.append(b"from :%d" % parents[0])
            out += [b"merge :%d" % p for p in parents[1:]]
        out += [b"deleteall", b"M 040000 " + tree + b" ", b""]
        imp.stdin.write(b"\n".join(out) + b"\n")
    imp.stdin.write(b"done\n")
    imp.stdin.close()
    cat.stdin.close()
    if imp.wait() != 0 or cat.wait() != 0:
        raise RuntimeError("could not rewrite history")
    tree_before = sh(["git", "rev-parse", "HEAD^{tree}"], repo, env).stdout
    sh(["git", "update-ref", "refs/heads/main", "refs/heads/bench-complete"], repo, env)
    sh(["git", "update-ref", "-d", "refs/heads/bench-complete"], repo, env)
    (repo / ".git" / "shallow").unlink(missing_ok=True)
    if sh(["git", "rev-parse", "HEAD^{tree}"], repo, env).stdout != tree_before:
        raise RuntimeError("history rewrite changed the tree")
    # Leave no ref to the old commits, so no tool can walk them.
    for ref in sh(["git", "for-each-ref", "--format=%(refname)", "refs/remotes", "refs/tags"], repo, env).stdout.split():
        sh(["git", "update-ref", "-d", ref], repo, env)
    (repo / ".git" / "FETCH_HEAD").unlink(missing_ok=True)
    sh(["git", "reflog", "expire", "--expire=now", "--all"], repo, env)
    return len(revs)


NA_HISTORY = "not applicable: `vepo log` shows a Delta's own revisions, not the Git history of a path"


def scenario_everyday_history(E: Env) -> list[Case]:
    """History of one path: `log -- <dir>`, `log -1 -- <file>` and `blame` of a large file."""
    fx = E.fx
    log_dir = fx.log_dir or str(Path(fx.edit_a.path).parent)
    log_file = fx.log_file or fx.edit_a.path
    blame = fx.blame_path or fx.edit_a.path
    base = E.copy("history-base")
    ensure_history(fx, base, E.env)
    commits = make_history_complete(base, E.env)
    sh(["git", "update-index", "-q", "--refresh"], base, E.env, check=False)
    if sh(["git", "status", "--porcelain", "--untracked-files=no"], base, E.env).stdout.strip():
        raise RuntimeError("history copy is dirty after the rewrite")
    blame_lines = (base / blame).read_bytes().count(b"\n")
    ops = [
        ("history: log of a directory", ["log", "--", log_dir], ["log", "-r", "::@", log_dir], log_dir),
        ("history: log -1 of a file", ["log", "-1", "--", log_file], ["log", "-r", "::@", "-n", "1", log_file], log_file),
        ("history: blame of a large file", ["blame", blame], ["file", "annotate", blame], f"{blame}, {blame_lines:,} lines"),
    ]
    # The reference result, from plain Git before any timing.
    expect = {name: sh(["git", *argv], base, E.env).stdout for name, argv, _, _ in ops}
    for name, out in expect.items():
        if not out.strip():
            raise RuntimeError(f"{fx.name}: `{name}` has no output; check the fixture's paths")
    # `jj log <path>` has no history simplification, so around merges it lists a few commits
    # `git log -- <path>` leaves out, and the reverse. The two agree exactly on non-merge commits
    # once Git is told not to simplify, and that set is what jj's result is checked against.
    log_ids = {
        name: set(sh(["git", "log", "--format=%H", "--full-history", "--no-merges", *argv[1:]], base, E.env).stdout.split())
        for name, argv, _, _ in ops[:2]
    }
    cases = []

    gits = []
    if E.wants("git"):
        g = E.copy("history-git", base)
        gits.append(("git (single checkout)", g, E.env, None, lambda what, argv: f"`git {' '.join(argv)}`; {commits:,} commits of history; defaults, no commit-graph"))
    if E.wants("git-tuned"):
        t = E.copy("history-git-tuned", base)
        tuned = TunedGit(E, t)
        gits.append((tuned.tool(), t, tuned.env, tuned, lambda what, argv: f"{what}; commit-graph with changed-path Bloom filters"))
    j = None
    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("history-jj", base)
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        sh(["jj", "status"], j, E.env)
    shutil.rmtree(base.parent, ignore_errors=True)

    def jj_verify(name: str, jj_argv: list[str], out: str, seen: dict) -> str | None:
        if name not in log_ids:
            n = len(out.splitlines())
            return None if n == blame_lines else f"annotated {n} lines, file has {blame_lines}"
        if seen.get("ok") == out:
            return None
        argv = ["::@ & ~merges()" if a == "::@" else a for a in jj_argv]
        ids = set(sh(["jj", *argv, "--no-graph", "-T", 'commit_id ++ "\\n"'], j, E.env).stdout.split())
        if ids != log_ids[name]:
            return (f"non-merge commits differ from `git log --full-history --no-merges`: jj {len(ids)}, "
                    f"git {len(log_ids[name])}, only jj {len(ids - log_ids[name])}, only git {len(log_ids[name] - ids)}")
        seen["ok"] = out
        return None

    for name, git_argv, jj_argv, what in ops:
        for tool, root, env, tg, describe in gits:
            note = describe(what, git_argv)
            box: dict = {}
            cases.append(Case(
                name, tool, setup=lambda tg=tg, root=root: (tg and (tg.sync(root), tg.verify(root)), {})[1],
                steps=lambda s, root=root, env=env, git_argv=git_argv, box=box: [
                    Step(git_argv[0], fn=lambda: box.__setitem__("o", sh(["git", *git_argv], root, env).stdout))],
                verify=lambda s, box=box, name=name: None if box["o"] == expect[name] else "output differs from plain Git's",
                teardown=lambda s: None, note=note,
            ))
        if j is not None:
            box, seen = {}, {}
            cases.append(Case(
                name, "jj", setup=lambda: {},
                steps=lambda s, jj_argv=jj_argv, box=box: [
                    Step(jj_argv[0], fn=lambda: box.__setitem__("o", sh(["jj", *jj_argv], j, E.env).stdout))],
                verify=lambda s, box=box, name=name, jj_argv=jj_argv, seen=seen: jj_verify(name, jj_argv, box["o"], seen),
                teardown=lambda s: None,
                note=f"`jj {' '.join(jj_argv)}`"
                + ("; no history simplification, so merges are listed differently from Git" if name in log_ids else ""),
            ))
        if E.wants("vepo"):
            cases.append(Case(name, "vepo", setup=lambda: {}, steps=lambda s: [], verify=lambda s: None,
                              teardown=lambda s: None, na=NA_HISTORY))
    return cases


def scenario_everyday_record(E: Env) -> list[Case]:
    """Record work: 10 edited files become one commit on the current branch."""
    edits = everyday_edits(E, 10)
    paths = [p for p, _, _ in edits]
    name = f"record: {len(edits)} edited files"
    cases = []

    g = E.copy("record-git")
    base = E.git(g, "rev-parse", "HEAD").stdout.strip()
    # The tree every tool must produce.
    write_edits(g, edits, True)
    E.git(g, "add", "--", *paths)
    want_tree = E.git(g, "write-tree").stdout.strip()
    E.git(g, "reset", "-q", "--hard", base)

    def git_case(tool: str, root: Path, env: dict, note: str, tuned: TunedGit | None = None) -> Case:
        def setup():
            if tuned:
                tuned.sync(root)
            sh(["git", "status"], root, env)
            if tuned:
                tuned.verify(root)
            return {}

        def verify(s):
            if sh(["git", "rev-parse", "HEAD^{tree}", "HEAD^"], root, env).stdout.split() != [want_tree, base]:
                return "wrong tree or parent"
            return "checkout not clean" if sh(["git", "status", "--porcelain"], root, env).stdout.strip() else None

        return Case(
            name, tool, setup=setup,
            steps=lambda s: [
                Step("edit", fn=lambda: write_edits(root, edits, True)),
                Step("add", ["git", "add", "--", *paths], root, env),
                Step("commit", ["git", *GIT_ID, "commit", "-qm", "record"], root, env),
            ],
            verify=verify,
            teardown=lambda s: sh(["git", "reset", "-q", "--hard", base], root, env),
            note=note,
        )

    if E.wants("git"):
        cases.append(git_case("git (single checkout)", g, E.env, "write the files, `git add`, `git commit`"))
    if E.wants("git-tuned"):
        t = E.copy("record-git-tuned")
        tuned = TunedGit(E, t)
        cases.append(git_case(tuned.tool(), t, tuned.env, f"the same, with {tuned.label}", tuned))

    if E.wants("jj") and shutil.which("jj"):
        j = E.copy("record-jj")
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        # Where jj sees phantom changes in a clean checkout, commit only the edited paths.
        phantom = jj_phantom_paths(j, E.env)
        only = paths if phantom else []

        def jj_verify(s):
            got = sh(["jj", "log", "--no-graph", "-r", "@-", "-T", 'commit_id ++ " " ++ parents.map(|c| c.commit_id()).join(",")'], j, E.env).stdout.split()
            tree = sh(["git", "rev-parse", f"{got[0]}^{{tree}}"], j, E.env).stdout.strip()
            return None if tree == want_tree and got[1] == base else "wrong tree or parent"

        cases.append(Case(
            name, "jj", setup=lambda: {},
            steps=lambda s: [
                Step("edit", fn=lambda: write_edits(j, edits, True)),
                Step("commit", ["jj", "commit", "-m", "record", *only], j, E.env),
            ],
            verify=jj_verify,
            teardown=lambda s: sh(["jj", "abandon", "@-"], j, E.env),
            note="write the files, `jj commit` (snapshot and commit; no staging step)"
            + (f"; commits only the edited paths, because jj shows {len(phantom)} other path(s) as modified in a clean checkout" if phantom else ""),
        ))

    if E.wants("vepo"):
        v = E.copy("record-vepo")
        E.v(v, "init")
        batch = vepo_batch_file(E, "record-batch.json", edits)

        def v_verify(s):
            if E.git(v, "rev-parse", "HEAD^{tree}", "HEAD^").stdout.split() != [want_tree, base]:
                return "wrong tree or parent"
            if any((v / p).read_bytes() != new for p, _, new in edits):
                return "checkout does not have the landed content"
            return "checkout not clean" if E.git(v, "status", "--porcelain").stdout.strip() else None

        cases.append(Case(
            name, "vepo", setup=lambda: (E.v(v, "new", "rec", "--force"), {})[1],
            steps=lambda s: [
                Step("edit", [E.vepo, "edit", "rec", "--batch", str(batch)], v, E.env),
                Step("land", [E.vepo, "land", "rec", "--delete", "-m", "record"], v, E.env),
            ],
            verify=v_verify,
            teardown=lambda s: E.git(v, "reset", "-q", "--hard", base),
            note="`vepo edit --batch` records the 10 files in a Delta, `vepo land` commits it and updates the checkout",
        ))
    return cases


def scenario_everyday_slot(E: Env) -> list[Case]:
    """Plain Git inside an open vepo Slot against a plain checkout and a plain worktree. People
    and tools run Git in Slots, so a Slot must not make Git slower."""
    edits = everyday_edits(E, 100)
    want = {p for p, _, _ in edits}
    plain = {"clean": "default Git configuration", "edited": "default Git configuration"}
    lanes = []

    if E.wants("git") or E.wants("worktree"):
        g = E.copy("slot-git")
        if E.wants("git"):
            lanes.append(git_lane("git (single checkout)", g, E.env, edits, plain))
        if E.wants("worktree"):
            wt = E.work / "slot-git" / "wt"
            E.git(g, "worktree", "add", "-q", "--detach", str(wt), "main")
            lanes.append(git_lane("git worktree", wt, E.env, edits, plain))

    if E.wants("vepo"):
        v = E.copy("slot-vepo")
        E.v(v, "init")
        slot = Path(E.v(v, "slot", "create", "everyday").stdout.strip())
        E.cleanups.append(lambda: (E.v(v, "slot", "remove", "everyday", check=False), E.v(v, "drop", "everyday", check=False)))
        lanes.append(git_lane("vepo slot (git inside)", slot, E.env, edits, {
            "clean": "`vepo slot create`, then the same Git commands inside the Slot directory",
            "edited": "files edited inside the Slot; its lease daemon is running",
        }))
    return lane_cases("in a Slot, git ", lanes, ["clean", "edited"], len(edits), want)


EVERYDAY = ["everyday-changed", "everyday-history", "everyday-record", "everyday-slot"]


SCENARIOS = {
    "start-edit": scenario_start_edit,
    "switch": scenario_switch,
    "open1": lambda E: scenario_open_n(E, 1),
    "open4": lambda E: scenario_open_n(E, 4),
    "open16": lambda E: scenario_open_n(E, 16),
    "edit-test": scenario_edit_test,
    "search": scenario_search,
    "combine": scenario_combine,
    "land": scenario_land,
    "lockfile-switch": scenario_lockfile_switch,
    "everyday-changed": scenario_everyday_changed,
    "everyday-history": scenario_everyday_history,
    "everyday-record": scenario_everyday_record,
    "everyday-slot": scenario_everyday_slot,
}
# Names that stand for several scenarios on the command line.
GROUPS = {"everyday": EVERYDAY}


# --------------------------------------------------------------------------- tiers

# `--slot-focus` leaves these out, whatever the tier.
SLOT_FOCUS_SKIPS = ("worktree", "worktrunk", "jj")
# `git-tuned`: Git with the scalar settings and a file-system monitor (TUNED_GIT_CONFIG, TunedGit),
# measured by the everyday scenarios. A proof run measures every family, so it always includes it.
FAMILIES = ("git", "git-tuned", "worktree", "sparse", "worktrunk", "clove", "jj", "ripgrep", "git-grep", "vepo")
TIERS = {
    "explore": {"iterations": 1, "warmup": 0, "tools": {"vepo"}},
    "compare": {"iterations": 3, "warmup": 1, "tools": {"vepo"}},
    "proof": {"iterations": 7, "warmup": 1, "tools": None},
}
# A run without --tier is the cheapest kind. Publication never depends on this default:
# results.json records the tier, and render_bench.py refuses anything but a quiet proof run.
DEFAULT_TIER = "explore"
ANCHOR_DRIFT = float(os.environ.get("VEPO_BENCH_ANCHOR_DRIFT", "0.10"))  # overridden by the tests
# Compare-tier results set this run's vepo timings against another run's competitor
# timings. Differences below this fraction are within what one machine varies by between
# runs, so every compare-tier output says they mean nothing.
COMPARE_MIN_DIFFERENCE = 0.15
COMPARE_NOTICE = (
    "Compare tier, for orientation only: vepo was measured in this run and the competitor rows "
    "marked stored were measured in an earlier one. "
    f"Differences under about {COMPARE_MIN_DIFFERENCE:.0%} are not meaningful, "
    "and nothing here may be published. Use --tier proof for numbers that count."
)
ANCHOR_ITERATIONS = (3, 25)  # at least 3; up to 25 while the samples add up to under 2 s
# Stored competitor results are only reused by the harness that produced them.
HARNESS_FILES = (Path(__file__), Path(proc_sampler.__file__))
HARNESS_VERSION = hashlib.sha256(b"".join(f.read_bytes() for f in HARNESS_FILES)).hexdigest()[:12]
# The noise floor is one measurement and can come out small by chance. A difference is a
# tie when it is under the floor or under this, whichever is larger.
MIN_TIE_PCT = 5.0


def tier_line(tier: str, chosen: bool, iterations: int, warmup: int, tools: object) -> str:
    """The first line a run prints: the tier it runs, and whether that was the default."""
    how = "" if chosen else " (the default; pass --tier proof for numbers that can be published)"
    return f"tier {tier}{how}: {iterations} iterations, {warmup} warm-up, tools: {tools}"


def family(tool: str) -> str:
    """Tool family of a result row's `tool` label."""
    tool = tool.removesuffix(NOISE_SUFFIX)
    if tool.startswith("vepo"):
        return "vepo"
    if tool.startswith("git (tuned"):
        return "git-tuned"
    if tool.startswith("git worktree (sparse"):
        return "sparse"
    if tool.startswith("git worktree"):
        return "worktree"
    if tool.startswith("jj"):
        return "jj"
    return {"Worktrunk": "worktrunk", "clove": "clove", "ripgrep": "ripgrep", "git grep": "git-grep"}.get(tool, "git")


def pick_control(group: list[Case]) -> Case:
    """The case of one scenario that runs twice: the plain Git baseline where the run
    measures one, else the nearest thing to it."""
    for want in (
        lambda c: c.tool.startswith("git (single checkout)"),
        lambda c: family(c.tool) == "git",
        lambda c: family(c.tool) == "worktree",
        lambda c: family(c.tool) == "git-grep",
        lambda c: family(c.tool) != "vepo",
    ):
        for c in group:
            if want(c):
                return c
    return group[0]  # a vepo-only run: vepo against itself


def add_noise_controls(cases: list[Case]) -> list[Case]:
    """Appends, for every scenario label among `cases`, a second copy of one case. The two
    copies run in the same interleaved loop on the same directory; how far apart their
    medians land is what this run cannot tell apart from noise."""
    out = list(cases)
    for scenario in dict.fromkeys(c.scenario for c in cases):
        control = pick_control([c for c in cases if c.scenario == scenario])
        out.append(dataclasses.replace(
            control, tool=control.tool + NOISE_SUFFIX, control_of=control.tool,
            note=f"same case as `{control.tool}`, run a second time to measure noise",
            samples=[], disk_mb=[], first_use=[], breakdown={}, failures=[], metrics={}, quiet_timeouts=0,
        ))
    return out


def apply_noise_floor(rows: list[dict]) -> dict:
    """Sets `noise_floor_pct` on every row of each scenario whose twins both produced a
    median: |a - b| / min(a, b), in percent. Returns {scenario: detail} for the metadata;
    where the floor could not be measured the detail says why and the rows get no field."""
    floors = {}
    for twin in [r for r in rows if r.get("noise_control_of")]:
        first = next((r for r in rows if r["scenario"] == twin["scenario"] and r["tool"] == twin["noise_control_of"]), None)
        a, b = (first or {}).get("median_ms"), twin.get("median_ms")
        detail = {"control": twin["noise_control_of"], "median_ms": [a, b], "n": [(first or {}).get("n", 0), twin.get("n", 0)]}
        if a is None or b is None:
            detail.update(spread_pct=None, why="a twin has no samples")
        elif min(a, b) <= 0:
            detail.update(spread_pct=None, why="too fast to time")
        else:
            detail["spread_pct"] = round(abs(a - b) / min(a, b) * 100, 2)
            for r in rows:
                if r["scenario"] == twin["scenario"]:
                    r["noise_floor_pct"] = detail["spread_pct"]
        floors[twin["scenario"]] = detail
    return floors


def _first_line(argv: list[str]) -> str | None:
    try:
        return (subprocess.run(argv, capture_output=True, text=True).stdout.splitlines() or [None])[0]
    except OSError:
        return None


def competitor_versions() -> dict:
    """Everything whose version can change a competitor's timing."""
    return {
        "git": _first_line(["git", "--version"]), "jj": _first_line(["jj", "--version"]),
        "worktrunk": _first_line(["wt", "--version"]), "clove": _first_line(["clove", "--version"]),
        "ripgrep": _first_line(["rg", "--version"]), "pnpm": _first_line(["pnpm", "--version"]),
        "node": _first_line(["node", "--version"]), "python": platform.python_version(),
    }


def machine_key(work: Path) -> dict:
    """What makes timings comparable between two runs: hardware, memory and the filesystem
    the work directory is on. A VM whose CPU or memory limit changes is a different machine."""
    work.mkdir(parents=True, exist_ok=True)
    key = {"system": sys.platform, "arch": platform.machine(), "cpus": os.cpu_count()}
    if sys.platform == "darwin":
        key["cpu"] = _first_line(["sysctl", "-n", "machdep.cpu.brand_string"])
        mem = _first_line(["sysctl", "-n", "hw.memsize"])
        key["memory_gb"] = round(int(mem) / 2**30) if mem and mem.isdigit() else None
    else:
        try:
            info = Path("/proc/cpuinfo").read_text()
            key["cpu"] = next((l.split(":", 1)[1].strip() for l in info.splitlines() if l.lower().startswith("model name")), None)
            key["memory_gb"] = round(int(Path("/proc/meminfo").read_text().split()[1]) / 2**20)
        except (OSError, ValueError, IndexError):
            key["cpu"] = key["memory_gb"] = None
    key["filesystem"] = fs_type(work)
    return key


def fs_type(path: Path) -> str | None:
    """Filesystem type of the volume `path` is (or will be) on; None if it can't be told."""
    path = Path(path)
    while not path.exists() and path != path.parent:
        path = path.parent
    if sys.platform.startswith("linux"):
        return _first_line(["stat", "-f", "-c", "%T", str(path)]) or None
    # BSD stat has no format for the filesystem type (`stat -f %T` is the file-type
    # character, "/" for a directory). `mount` lists it.
    try:
        return mount_fs_type(subprocess.run(["mount"], capture_output=True, text=True).stdout, path.resolve())
    except OSError:
        return None


def mount_fs_type(mount_output: str, path: Path) -> str | None:
    """Filesystem type of the mount point holding `path`, from BSD `mount` output:
    `/dev/disk3s5 on /System/Volumes/Data (apfs, local, journaled)`."""
    best: tuple[int, str] | None = None
    for line in mount_output.splitlines():
        m = re.match(r".+? on (/.*) \(([^,)]+)", line)
        if not m:
            continue
        point = Path(m.group(1))
        if (path == point or point in path.parents) and (best is None or len(point.parts) > best[0]):
            best = (len(point.parts), m.group(2))
    return best[1] if best else None


_tilde = bench_guard.tilde  # the home directory written as `~`


def filesystems(work: Path, fixtures: Path) -> dict:
    """Filesystem type of every directory a tool's data, caches or build output can land in.
    A comparison across two filesystems is not like for like; `mixed` says so."""
    places = {
        # Each tool's copy of the fixture, the worktrees and Slots made from it, and vepo's
        # skeleton, index, dependency and VEPO_CACHE_DIR caches all live under the work directory.
        "work": work,
        "fixtures": fixtures,
        "tmp": Path(tempfile.gettempdir()),
        # A Slot's Cargo build output and dependency environments go here whatever
        # VEPO_CACHE_DIR says.
        "vepo_home_cache": Path.home() / ".cache" / "vepo",
    }
    out = {name: {"path": _tilde(path), "type": fs_type(path)} for name, path in places.items()}
    types = {v["type"] for v in out.values()}
    out["mixed"] = None if None in types else len(types) > 1
    return out


def binary_identity(vepo: Path) -> dict:
    """Which build is being measured: the hash of the file, and the revision the binary
    itself reports (never the revision of the repository this script sits in)."""
    info = {"path": _tilde(vepo), "sha256": None, "size_bytes": None,
            "version": None, "revision": None, "dirty": None}
    try:
        digest = hashlib.sha256()
        with open(vepo.resolve(), "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                digest.update(block)
        info["sha256"] = digest.hexdigest()
        info["size_bytes"] = vepo.resolve().stat().st_size
    except OSError:
        pass
    info["version"] = _first_line([str(vepo), "--version"])
    # `vepo 0.1.0 (9d5071b, dirty)`; a build made outside a Git checkout prints `(unknown)`.
    m = re.search(r"\(([0-9a-f]{7,40}), (dirty|clean)\)", info["version"] or "")
    if m:
        info["revision"], info["dirty"] = m.group(1), m.group(2) == "dirty"
    return info


def unpublishable_binary(binary: dict) -> str | None:
    """Why results from this binary can't be proof, or None: a published number has to name
    the clean revision it measured."""
    if not binary.get("revision"):
        return f"the vepo binary reports no revision ({binary.get('version') or 'no --version output'})"
    if binary.get("dirty"):
        return f"the vepo binary was built from a dirty tree ({binary['revision']})"
    return None


METRIC_NOTES = {
    "max_ms / p95_ms": "worst and 95th-percentile wall time; nearest rank, so p95 is the maximum when n < 20 (p95_is_max)",
    "cpu_ms": "cpu_waited_ms + cpu_detached_ms: user + system CPU of the tool's whole process tree, median per iteration",
    "cpu_waited_ms": "CPU of every child the harness waited for during the timed steps, from wait4",
    "cpu_detached_ms": "CPU used, until quiet, by processes the tool left running (sampled)",
    "quiet_ms": "from the last timed command returning until those processes used under 5% of a core "
                "over 0.5 s, or were gone; 0 when nothing was left running",
    "peak_rss_mb": "peak of the summed resident memory of the tool's process tree, sampled; never below the largest single child",
    "idle_rss_mb": "summed resident memory of what the tool left running, once quiet; 0 when nothing was",
    "quiet_timeouts": "iterations in which the tree was still busy at the timeout; they have no quiet_ms or idle_rss_mb",
    "noise_floor_pct": "difference between the medians of one tool run twice in the same loop; "
                       "differences under it, or under 5%, are ties",
    "cache_state": "warm = at least one untimed round ran first and nothing is dropped; no warm-up; "
                   "cold tool cache = the case deletes the tool's cache before every iteration",
    "absent": "a metric this run could not measure is absent, never zero",
}




class BaselineStore:
    """Competitor results from earlier runs, for the compare tier. One file per
    (machine, fixture, scenario); an entry is used only if its whole key matches."""

    def __init__(self, root: Path, machine: dict):
        self.machine = machine
        self.machine_id = hashlib.sha256(json.dumps(machine, sort_keys=True).encode()).hexdigest()[:12]
        self.dir = root / self.machine_id

    def key(self, repo: str, fixture_commit: str, scenario: str, versions: dict) -> dict:
        return {"harness": HARNESS_VERSION, "machine": self.machine, "fixture": repo,
                "fixture_commit": fixture_commit, "scenario": scenario, "tools": versions}

    def path(self, key: dict) -> Path:
        return self.dir / f"{key['fixture']}-{key['scenario']}.json"

    def lookup(self, key: dict, anchor_ms: float) -> tuple[dict | None, str]:
        """(entry, "") if a stored entry can stand in for the competitors, else (None, why)."""
        try:
            entry = json.loads(self.path(key).read_text())
        except (OSError, ValueError):
            return None, "nothing stored for this machine"
        if entry.get("key") != key:
            changed = sorted(k for k in key if entry.get("key", {}).get(k) != key[k])
            return None, f"stored results have a different {', '.join(changed)}"
        drift = anchor_ms / entry["anchor_ms"] - 1
        if abs(drift) > ANCHOR_DRIFT:
            return None, f"anchor drifted {drift:+.0%} ({entry['anchor_ms']:.1f} ms stored, {anchor_ms:.1f} ms now)"
        return entry, ""

    def save(self, key: dict, anchor_ms: float, rows: list[dict], tier: str) -> None:
        # A scenario with no competitor rows (it does not apply to this fixture) is stored too,
        # so a compare run does not look for competitors every time.
        competitors = [r for r in rows if family(r["tool"]) != "vepo" and not r.get("noise_control_of")]
        rows = [r for r in competitors if r.get("median_ms") is not None]
        # Competitors that produced no result here. A compare run that uses this entry has
        # no row for them, and says so.
        failed = [r["tool"] for r in competitors if r.get("median_ms") is None and r["tool"] != "(setup)"]
        self.dir.mkdir(parents=True, exist_ok=True)
        entry = {"key": key, "anchor_ms": anchor_ms, "measured": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                 "tier": tier, "load": bench_guard.record(), "rows": rows, "failed": failed}
        tmp = self.path(key).with_suffix(".tmp")
        tmp.write_text(json.dumps(entry, indent=2))
        tmp.replace(self.path(key))


def baseline_refusal(asked: bool, iterations: int, load: dict | None) -> str | None:
    """Why this run's competitor results must not be stored for later compare runs, or None.
    A stored entry stands in for a measurement, so it has to be as good as a proof run's."""
    if not asked:
        return "not asked to (--save-baselines)"
    if iterations < TIERS["proof"]["iterations"]:
        return f"{iterations} iterations, fewer than the {TIERS['proof']['iterations']} of a proof run"
    if (load or {}).get("noisy"):
        return "noisy run (" + "; ".join(load.get("noisy_reasons", [])) + ")"
    return None


def measure_anchor(E: Env) -> float:
    """Median time of a plain `git worktree add` of the fixture: one cheap measurement that
    tells a compare run whether the machine still behaves as it did when the competitors
    were stored."""
    repo = E.copy("anchor")
    wt = E.work / "anchor" / "wt"
    # On a small repository this takes 20 ms, mostly process startup, and three samples
    # scatter by more than the 10% tolerance. Take more of them while they are cheap.
    least, most = ANCHOR_ITERATIONS
    samples = []
    for i in range(1 + most):  # first one is a warm-up
        t0 = time.perf_counter()
        sh(["git", "worktree", "add", "-q", "--detach", str(wt), "main"], repo, E.env)
        dt = (time.perf_counter() - t0) * 1000
        E.git(repo, "worktree", "remove", "--force", str(wt))
        if i:
            samples.append(dt)
        if len(samples) >= least and sum(samples) >= 2000:
            break
    shutil.rmtree(repo.parent, ignore_errors=True)
    return round(statistics.median(samples), 2)


def stored_rows(entry: dict, measured: set[str] | None) -> list[dict]:
    """Stored rows for the families this run did not measure, labelled as stored."""
    out = []
    for r in entry["rows"]:
        if measured is not None and family(r["tool"]) in measured:
            continue
        r = dict(r)
        # The noise floor of the run that stored the row says nothing about this run.
        floor = r.pop("noise_floor_pct", None)
        out.append(dict(r, source="stored", stored={"measured": entry["measured"], "tier": entry["tier"],
                                                    "anchor_ms": entry["anchor_ms"], "noise_floor_pct": floor}))
    return out


def tool_versions(vepo: str) -> dict:
    out = {}
    for name, argv in {
        "vepo": [vepo, "--version"], "git": ["git", "--version"], "jj": ["jj", "--version"],
        "watchman": ["watchman", "--version"], "worktrunk": ["wt", "--version"], "clove": ["clove", "--version"], "ripgrep": ["rg", "--version"], "mergiraf": ["mergiraf", "--version"],
    }.items():
        try:
            out[name] = subprocess.run(argv, capture_output=True, text=True).stdout.splitlines()[0]
        except Exception:  # noqa: BLE001
            out[name] = None
    return out


def machine() -> dict:
    info = {"platform": platform.platform(), "machine": platform.machine(), "cpus": os.cpu_count()}
    if sys.platform == "darwin":
        info["cpu"] = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip()
    try:
        info["loadavg_start"] = os.getloadavg()
    except OSError:
        pass
    info["uptime_start"] = uptime()
    return info


def header(meta: dict) -> str:
    """What kind of run this was, above the tables in results.md."""
    out = []
    tier = meta.get("tier", "proof")
    if tier != "proof":
        out.append(f"> **{tier.capitalize()}-tier run: not for docs or the README.** Published numbers come from `--tier proof`.")
    if tier == "compare":
        out.append(f">\n> {(meta.get('comparison') or {}).get('note', COMPARE_NOTICE)}")
    load = meta.get("load") or {}
    if load.get("noisy"):
        out.append("> **Noisy run: not for docs or the README.** " + "; ".join(load["noisy_reasons"]) + ".")
    base = meta.get("baselines")
    if base:
        anchors = ", ".join(f"{repo} {ms:.1f} ms" for repo, ms in base["anchor_ms"].items())
        out.append(f"\nAnchor (plain `git worktree add`): {anchors}.")
        if base["stored"]:
            out.append("Competitor rows marked *stored* were not re-measured in this run.")
        reasons: dict[str, list[str]] = {}
        for scen, why in base["remeasured"].items():
            reasons.setdefault(why, []).append(scen)
        for why, scens in reasons.items():
            out.append(f"Competitors re-measured for {', '.join(scens)}: {why}.")
        for scen, tools in (base.get("omitted") or {}).items():
            out.append(f"No stored result for {', '.join(f'`{t}`' for t in tools)} in {scen} "
                       "(it had none when the entry was stored), so it is missing from that comparison.")
        if base.get("saved"):
            out.append(f"Competitor results stored for later compare runs: {', '.join(base['saved'])}.")
    fs = meta.get("filesystems") or {}
    if fs.get("mixed"):
        kinds = ", ".join(f"{name} {v['type']}" for name, v in fs.items() if isinstance(v, dict))
        out.append(f"\n> **More than one filesystem is involved** ({kinds}). Check that every tool's data and build output sit on the same one.")
    binary = meta.get("binary") or {}
    if binary.get("sha256"):
        rev = binary["revision"] or "unknown revision"
        out.append(f"\nvepo binary: `{rev}`{' (dirty)' if binary.get('dirty') else ''}, sha256 `{binary['sha256'][:16]}`.")
    return "\n".join(out) + "\n" if out else ""


def _cell(value: float | None, unit: str) -> str:
    return "—" if value is None else f"{value:.1f} {unit}"


def uptime() -> str | None:
    try:
        return subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip() or None
    except OSError:
        return None


def render_markdown(results: list[dict]) -> str:
    lines = []
    by = {}
    for r in results:
        by.setdefault((r["repo"], r["scenario"]), []).append(r)
    for (repo, scen), rows in by.items():
        lines.append(f"\n### {repo}: {scen}\n")
        floor = next((r["noise_floor_pct"] for r in rows if r.get("noise_floor_pct") is not None and r.get("source") != "stored"), None)
        twin = next((r for r in rows if r.get("noise_control_of")), None)
        if floor is not None:
            lines.append(f"Noise floor: {floor:.1f}% (`{twin['noise_control_of']}` run twice in the same loop). "
                         f"A difference smaller than that, or than {MIN_TIE_PCT:g}%, is a tie.\n")
        elif twin is not None:
            lines.append("Noise floor: not measured (a noise-control row has no samples), so no difference here is established.\n")
        lines.append("| Tool | Median | p25–p75 | p95 | Max | n | CPU | Quiet after | Peak RSS | Idle RSS | Result |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
        ok = [r for r in rows if r.get("median_ms") is not None and not r.get("noise_control_of")]
        best = min((r["median_ms"] for r in ok), default=None)
        for r in rows:
            if r.get("na"):
                lines.append(f"| {r['tool']} | — | — | 0 | {r['na']} |")
                continue
            if r.get("median_ms") is None:
                lines.append(f"| {r['tool']} | — | — | — | — | 0 | — | — | — | — | FAILED: {r['failures'][0][:120] if r['failures'] else 'no samples'} |")
                continue
            ratio = ""
            if best and r["median_ms"] != best and not r.get("noise_control_of"):
                times = r["median_ms"] / best
                if floor is None:
                    ratio = f" ({times:.1f}× best)"
                elif (times - 1) * 100 < floor:
                    ratio = f" (tie with best: within the {floor:.1f}% noise floor)"
                elif (times - 1) * 100 < MIN_TIE_PCT:
                    ratio = f" (tie with best: under the {MIN_TIE_PCT:g}% minimum band; noise floor {floor:.1f}%)"
                else:
                    ratio = f" ({times:.1f}× best; noise floor {floor:.1f}%)"
            status = "ok" if not r["failures"] else f"{len(r['failures'])} failed"
            tool = r["tool"]
            if r.get("source") == "stored":
                status += f", stored {r['stored']['measured'][:10]}"
                tool += " *(stored)*"
            if r.get("quiet_timeouts"):
                status += f", still busy after {QUIET_TIMEOUT_S:g} s in {r['quiet_timeouts']} iteration(s)"
            p95_cell = "—" if r.get("p95_ms") is None else f"{r['p95_ms']:.1f}" + (" (= max)" if r.get("p95_is_max") else "")
            lines.append(
                f"| {tool} | {r['median_ms']:.1f} ms{ratio} | {r['p25_ms']:.1f}–{r['p75_ms']:.1f} | {p95_cell} "
                f"| {_cell(r.get('max_ms'), 'ms')} | {r['n']} | {_cell(r.get('cpu_ms'), 'ms')} | {_cell(r.get('quiet_ms'), 'ms')} "
                f"| {_cell(r.get('peak_rss_mb'), 'MB')} | {_cell(r.get('idle_rss_mb'), 'MB')} | {status} |"
            )
    if lines:
        lines.append("\n— = not measured. p95 is the maximum where n < 20 (nearest rank, no interpolation). "
                     "CPU is user + system over the tool's process tree, including what it leaves running. "
                     "Quiet after is how long that took to go idle once the command returned.")
    return "\n".join(lines) + "\n"


def write_json(path: Path, payload: dict) -> None:
    """Publish a complete snapshot even if a later write is interrupted."""
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2))
    tmp.replace(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vepo", required=True)
    ap.add_argument("--repos", default="requests,vue")
    ap.add_argument("--scenarios", default=",".join(s for s in SCENARIOS if s not in EVERYDAY),
                    help="comma-separated scenario names (default: all but the everyday ones); `everyday` stands for "
                         + ", ".join(EVERYDAY) + ", which measure plain Git, tuned Git (family git-tuned), jj and vepo")
    ap.add_argument("--tier", choices=tuple(TIERS), default=None,
                    help=f"explore: vepo only, 1 iteration; compare: vepo against stored competitor results; "
                         f"proof: every tool re-measured, the only tier that can be published (default: {DEFAULT_TIER})")
    ap.add_argument("--tools", default=None,
                    help=f"comma-separated tool families to measure, explore and compare tiers only: {', '.join(FAMILIES)}")
    ap.add_argument("--iterations", type=int, default=None, help="timed iterations (default: the tier's, 1/3/7)")
    ap.add_argument("--warmup", type=int, default=None, help="untimed iterations first (default: the tier's, 0/1/1)")
    ap.add_argument("--save-baselines", action="store_true",
                    help="store this run's competitor results for later compare runs (off by default: it adds an "
                         "anchor measurement per repository and writes to the baselines directory; needs a quiet "
                         "run of at least the proof tier's iterations)")
    ap.add_argument("--baselines", default=None,
                    help="directory of stored competitor results (default: ~/.cache/vepo-bench/baselines)")
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "vepo-bench" / "fixtures"))
    ap.add_argument("--pin", action="append", default=[], metavar="FIXTURE=COMMIT",
                    help="check a fixture out at this upstream commit instead of the one configured in FIXTURES")
    ap.add_argument("--work", default=None, help="work directory (default: <out>/work)")
    ap.add_argument("--out", default="bench-results")
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--slot-focus", action="store_true",
                    help="Only openN and start-edit. Skip full worktrees, Worktrunk and jj including fixture setup.")
    args = ap.parse_args()
    # Remember whether the tier was asked for, so the run can say when it used the default.
    tier_chosen = args.tier is not None
    if not tier_chosen:
        args.tier = DEFAULT_TIER

    global SAMPLER_ERROR
    SAMPLER_ERROR = None
    tier = TIERS[args.tier]
    tools = tier["tools"]
    if args.tools:
        if args.tier == "proof":
            ap.error("--tier proof re-measures every tool; use --tier explore or compare with --tools")
        tools = set(args.tools.split(","))
        if tools - set(FAMILIES):
            ap.error(f"unknown tool families: {', '.join(sorted(tools - set(FAMILIES)))} (known: {', '.join(FAMILIES)})")
    if args.iterations is None:
        args.iterations = tier["iterations"]
    if args.warmup is None:
        args.warmup = tier["warmup"]
    if args.save_baselines and (args.tier == "explore" or args.slot_focus):
        ap.error("--save-baselines needs a run that measures every tool: --tier proof or compare, without --slot-focus")
    if args.slot_focus and set(args.scenarios.split(",")) - {"open1", "open4", "open16", "start-edit"}:
        ap.error("--slot-focus requires explicit open1, open4, open16 or start-edit scenarios")
    apply_pins(args.pin)
    vepo = Path(args.vepo).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = Path(args.work).resolve() if args.work else out / "work"
    bench_guard.watch_disk(work)
    scenarios = [s for name in args.scenarios.split(",") for s in GROUPS.get(name, [name])]
    results = []
    load, cpus = os.getloadavg()[0], os.cpu_count() or 1
    if load > cpus:
        print(f"warning: load average {load:.1f} on {cpus} CPUs; timings will be noisy", flush=True)
    meta = {"machine": machine(), "tools": tool_versions(str(vepo)), "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "iterations": args.iterations, "warmup": args.warmup, "slot_focus": args.slot_focus,
            "tier": args.tier, "measured_tools": sorted(tools) if tools else "all", "harness_version": HARNESS_VERSION}
    meta["binary"] = binary_identity(vepo)
    if why := unpublishable_binary(meta["binary"]):
        # The run still measures; render_bench.py refuses its rows as proof.
        print(f"warning: {why}; render_bench.py will not publish this run", flush=True)
    meta["filesystems"] = filesystems(work, Path(args.cache))
    meta["run_conditions"] = {
        "order": "round 1 runs the tools in the scenario's order; later rounds follow a Williams design "
                 "(every tool in every position, a different tool before it each round); see tool_order",
        "page_cache": "not dropped between iterations or tools",
        "sampling": f"process table every {proc_sampler.INTERVAL_S:g} s while a case runs and until it is quiet",
        "quiet_before_next_tool": f"the harness waits (untimed, at most {QUIET_TIMEOUT_S:g} s) for what a tool left running to go quiet",
    }
    meta["tool_order"] = {}
    meta["noise_floor"] = {}
    meta["metrics"] = dict(METRIC_NOTES)
    if meta["filesystems"]["mixed"]:
        print("warning: more than one filesystem is involved: "
              + ", ".join(f"{k} {v['type']}" for k, v in meta["filesystems"].items() if isinstance(v, dict)), flush=True)
    # Explore never touches the store. Compare reads it. Any run that measured every tool
    # writes it, but only when asked to with --save-baselines: a plain proof run measures
    # no anchor and writes nothing outside its output directory. A `--slot-focus` run
    # leaves tools out, so it neither reads nor writes the store.
    store = None
    if (args.tier == "compare" or args.save_baselines) and not args.slot_focus:
        store = BaselineStore(Path(args.baselines) if args.baselines else bench_guard.bench_dir() / "baselines", machine_key(work))
        versions = competitor_versions()
        meta["baselines"] = {"dir": _tilde(store.dir), "anchor_ms": {}, "stored": [], "remeasured": {},
                             "saved": [], "not_saved": {}, "omitted": {}}
    if args.tier == "compare":
        meta["comparison"] = {"kind": "cross-run", "publishable": False,
                              "min_meaningful_difference": COMPARE_MIN_DIFFERENCE, "note": COMPARE_NOTICE}
    print(tier_line(args.tier, tier_chosen, args.iterations, args.warmup, meta["measured_tools"]), flush=True)
    if args.tier == "compare":
        print(COMPARE_NOTICE, flush=True)
    for repo_name in args.repos.split(","):
        fx = FIXTURES[repo_name]
        pristine = ensure_fixture(fx, Path(args.cache))
        meta.setdefault("fixtures", {})[repo_name] = fixture_record(fx, pristine)
        anchor_ms = None
        if store:
            anchor_ms = measure_anchor(Env(fx, pristine, work, vepo))
            meta["baselines"]["anchor_ms"][repo_name] = anchor_ms
            print(f"[{repo_name}] anchor (git worktree add): {anchor_ms:.1f} ms", flush=True)
        if any(s in EVERYDAY for s in scenarios):
            meta["tuned_git"] = {"config": TUNED_GIT_CONFIG, "fsmonitor": fsmonitor_kind(pristine)}
        for scen in scenarios:
            if repo_name == "linux" and scen == "open16":
                continue
            measure, entry, key = tools, None, None
            if store:
                key = store.key(repo_name, meta["fixtures"][repo_name]["head"], scen, versions)
                if args.tier == "compare":
                    entry, why = store.lookup(key, anchor_ms)
                    if entry is None:
                        # Nothing usable is stored: measure the competitors now and store them.
                        measure = None
                        meta["baselines"]["remeasured"][f"{repo_name}/{scen}"] = why
                        print(f"[{repo_name}] {scen}: re-measuring competitors ({why})", flush=True)
                    else:
                        meta["baselines"]["stored"].append(f"{repo_name}/{scen}")
                        if entry.get("failed"):
                            # The stored run has no result for these, so this comparison lacks them.
                            meta["baselines"]["omitted"][f"{repo_name}/{scen}"] = entry["failed"]
                            print(f"[{repo_name}] {scen}: no stored result for {', '.join(entry['failed'])}; "
                                  "missing from this comparison", flush=True)
            E = Env(fx, pristine, work, vepo, measure)
            E.slot_focus = args.slot_focus
            global DISK_ROOT, PROC_SCOPE
            DISK_ROOT = E.work
            print(f"[{repo_name}] {scen} ...", flush=True)
            # Processes running before the scenario's setup are not the tools' doing.
            try:
                PROC_SCOPE = ProcScope(str(E.work), str(vepo), frozenset(proc_sampler.snapshot()))
            except proc_sampler.SamplerUnavailable as exc:
                PROC_SCOPE = None
                meta["sampler_error"] = str(exc)[:300]
            try:
                cases = add_noise_controls(SCENARIOS[scen](E))
            except Exception as exc:  # noqa: BLE001
                results.append({"repo": repo_name, "scenario": scen, "tool": "(setup)", "n": 0, "failures": [str(exc)[:800]]})
                print(f"  setup failed: {exc}", flush=True)
                E.clove_cleanup()
                E.cleanup()
                if not args.keep_work:
                    shutil.rmtree(E.work, ignore_errors=True)
                continue

            def save_round(completed: int) -> None:
                # A checkpoint is diagnostic. Only finished scenarios enter results.json.
                write_json(out / "progress.json", {
                    "meta": meta, "repo": repo_name, "scenario": scen,
                    "completed": completed, "partial": True,
                    "rows": [summarize(case) for case in cases],
                })
                print(f"  [{repo_name}] {scen} round {completed}/{args.iterations}", flush=True)

            try:
                meta["tool_order"][f"{repo_name}/{scen}"] = run_cases(cases, args.iterations, args.warmup, save_round)
            finally:
                PROC_SCOPE = None
            if SAMPLER_ERROR:
                meta["sampler_error"] = SAMPLER_ERROR
            rows = [dict(summarize(c), repo=repo_name) for c in cases]
            for r in rows:
                if r.get("cache_state") == "warm" and not args.warmup:
                    r["cache_state"] = "no warm-up"
            floors = apply_noise_floor(rows)
            for label, detail in floors.items():
                meta["noise_floor"][f"{repo_name}/{label}"] = detail
            for r in rows:
                results.append(r)
                med = f"{r['median_ms']:.1f} ms" if r.get("median_ms") is not None else ("n/a" if r.get("na") else "FAILED")
                extra = "" if r.get("cpu_ms") is None else f"  cpu {r['cpu_ms']:.0f} ms"
                extra += "" if r.get("peak_rss_mb") is None else f"  peak {r['peak_rss_mb']:.0f} MB"
                extra += "" if not r.get("quiet_ms") else f"  quiet after {r['quiet_ms']:.0f} ms"
                print(f"  {r['tool']:50s} {med:>12s}{extra}  {('; '.join(r['failures']))[:160]}", flush=True)
            for label, detail in floors.items():
                spread = "not measured" if detail["spread_pct"] is None else f"{detail['spread_pct']:.1f}%"
                print(f"  noise floor, {label} ({detail['control']} twice): {spread}; "
                      f"differences under it, or under {MIN_TIE_PCT:g}%, are ties", flush=True)
            if store and measure is None:
                refused = baseline_refusal(args.save_baselines, args.iterations, bench_guard.record())
                if refused:
                    meta["baselines"]["not_saved"][f"{repo_name}/{scen}"] = refused
                    print(f"  competitor results not stored for later compare runs: {refused}", flush=True)
                else:
                    store.save(key, anchor_ms, rows, args.tier)
                    meta["baselines"]["saved"].append(f"{repo_name}/{scen}")
            if entry:
                for r in stored_rows(entry, measure):
                    results.append(r)
                    print(f"  {r['tool']:34s} {r['median_ms']:>9.1f} ms  (stored {r['stored']['measured'][:10]})", flush=True)
            meta["load"] = bench_guard.record()
            write_json(out / "results.json", {"meta": meta, "results": results})
            (out / "progress.json").unlink(missing_ok=True)
            E.clove_cleanup()
            E.cleanup()
            if not args.keep_work:
                shutil.rmtree(E.work, ignore_errors=True)
    try:
        meta["loadavg_end"] = os.getloadavg()
    except OSError:
        pass
    meta["uptime_end"] = uptime()
    meta["load"] = bench_guard.record()
    write_json(out / "results.json", {"meta": meta, "results": results})
    heading = "Focused Slot comparison (excludes full worktrees, Worktrunk and jj).\n" if args.slot_focus else ""
    (out / "results.md").write_text(header(meta) + heading + render_markdown(results))
    print(f"\nwrote {out / 'results.json'} and {out / 'results.md'} ({args.tier} tier"
          + ("" if args.tier == "proof" else ", not for publication") + ")")
    if args.tier == "compare":
        print(COMPARE_NOTICE, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("git_workflow_bench", main))
