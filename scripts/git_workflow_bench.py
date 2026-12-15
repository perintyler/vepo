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
      --repos requests,vue,linux --iterations 7 --out bench-results

Fixtures are cloned into --cache (default ~/.cache/vepo-bench/fixtures) at pinned
commits. Each tool gets its own APFS/reflink copy of the fixture, and vepo's
caches are redirected into the work directory so nothing outside it is touched
except `~/.cache/vepo-bench`.
"""

from __future__ import annotations

import argparse
import json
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
    commit: str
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


def sh(argv: list[str], cwd: Path, env: dict | None = None, check: bool = True, capture: bool = True):
    p = subprocess.run(argv, cwd=cwd, env=env, text=True, capture_output=capture)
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


def ensure_fixture(fx: Fixture, cache: Path) -> Path:
    repo = cache / fx.name
    marker = repo / ".bench-ready"
    if marker.exists():
        validate_fixture(fx, repo)
        return repo
    if repo.exists():
        shutil.rmtree(repo)
    cache.mkdir(parents=True, exist_ok=True)
    # Every fixture is pinned: fetch exactly `fx.commit` (depth 1), never a moving branch tip.
    sh(["git", "init", "-q", "-b", "main", str(repo)], cwd=cache)
    sh(["git", "remote", "add", "origin", fx.url], cwd=repo)
    sh(["git", "fetch", "-q", "--depth", "1", "origin", fx.commit], cwd=repo)
    sh(["git", "checkout", "-q", "-B", "main", "FETCH_HEAD"], cwd=repo)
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
    marker.write_text("ok\n")
    with open(repo / ".git" / "info" / "exclude", "a") as fh:
        fh.write("\n.bench-ready\n")
    return repo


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
    # Set when the tool has no equivalent operation: the case is listed, not run.
    na: str = ""
    samples: list[float] = field(default_factory=list)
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
            p = subprocess.run(st.argv, cwd=st.cwd, env=st.env, capture_output=True, text=True)
            if p.returncode != 0:
                raise RuntimeError(f"step {st.label!r} failed rc={p.returncode}: {(p.stderr or p.stdout)[-600:]}")
        dt = (time.perf_counter() - t0) * 1000
        case.breakdown.setdefault(st.label, []).append(dt)
        total += dt
    return total


# Volume whose used space is sampled around each case (physical growth, so copy-on-write
# sharing counts once). Set per scenario; noisy if other processes write to the same volume.
DISK_ROOT: Path | None = None


def run_cases(cases: list[Case], iterations: int, warmup: int) -> None:
    for i in range(warmup + iterations):
        for case in cases:  # interleave tools within each iteration
            if case.na or len(case.failures) >= 2:
                continue
            state = None
            try:
                state = case.setup()
                used0 = shutil.disk_usage(DISK_ROOT).used if DISK_ROOT else None
                ms = run_steps(case.steps(state), case)
                used1 = shutil.disk_usage(DISK_ROOT).used if DISK_ROOT else None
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
            breakdown_median_ms={k: round(statistics.median(v), 2) for k, v in case.breakdown.items() if v},
        )
    if case.first_use:
        out["first_use"] = case.first_use
    if case.disk_mb:
        out["disk_growth_mb_median"] = round(statistics.median(case.disk_mb), 1)
    return out


# --------------------------------------------------------------------------- environment


class Env:
    def __init__(self, fx: Fixture, pristine: Path, work: Path, vepo: Path):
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

    if fx.sparse_dir:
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

    if shutil.which("clove"):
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
            setup=lambda: {"n": "line"},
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

    if shutil.which("jj"):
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

    if shutil.which("jj"):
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

    if fx.sparse_dir:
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

    if shutil.which("clove"):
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
            verify=lambda s: runnable(s["paths"]),
            teardown=lambda s: sh(["clove", "rm", "--all", "--purge", "--force"], cl, E.env, check=False),
            note="clove new from a golden image built before timing (clove init)",
        ))

    if shutil.which("wt"):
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
    g = E.copy("git-loop")
    cases.append(Case(
        "edit+test", "git (single checkout)",
        setup=lambda: {},
        steps=lambda s: [Step("edit", fn=lambda: E.apply(g, ea)), Step("test", fx.test, g, E.test_env)],
        verify=lambda s: None if (g / ea.path).read_text() == E.expected(ea) else "content",
        teardown=lambda s: E.git(g, "checkout", "-q", "--", ea.path),
    ))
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
    E.v(g, "init")
    E.v(g, "new", "s")
    for kind, pat in (("literal", fx.literal), ("regex", fx.regex)):
        fixed = ["-F"] if kind == "literal" else []
        truth = _grep_files_rg(sh(["git", "grep", "-l", *(["-F"] if kind == "literal" else ["-E"]), pat, "HEAD"], g, E.env).stdout.replace("HEAD:", ""))

        def check(out_files, truth=truth):
            return None if out_files == truth else f"files differ: missing={sorted(truth - out_files)[:3]} extra={sorted(out_files - truth)[:3]}"

        rg_box = {}
        cases.append(Case(
            f"search {kind}", "ripgrep", setup=lambda: {},
            steps=lambda s, fixed=fixed, pat=pat, rg_box=rg_box: [Step("rg", fn=lambda: rg_box.__setitem__("o", sh(["rg", "-l", "--hidden", "-g", "!.git", "-g", "!.vepo", "-g", "!node_modules", "-g", "!.venv", *fixed, pat, "."], g, E.env, check=False).stdout))],
            verify=lambda s, rg_box=rg_box, check=check: check(_grep_files_rg(rg_box["o"])),
            teardown=lambda s: None,
        ))
        gg_box = {}
        cases.append(Case(
            f"search {kind}", "git grep", setup=lambda: {},
            steps=lambda s, kind=kind, pat=pat, gg_box=gg_box: [Step("git grep", fn=lambda: gg_box.__setitem__("o", sh(["git", "grep", "-l", *(["-F"] if kind == "literal" else ["-E"]), pat], g, E.env, check=False).stdout))],
            verify=lambda s, gg_box=gg_box, check=check: check(_grep_files_rg(gg_box["o"])),
            teardown=lambda s: None,
        ))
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
            ))
    return cases


def scenario_combine(E: Env) -> list[Case]:
    """Combine two lines of work that edit different declarations of the same file."""
    fx = E.fx
    want = E.expected(fx.edit_a, fx.edit_b)
    path = fx.edit_a.path
    cases = []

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
    if shutil.which("jj"):
        j = E.copy("combine-jj")
        _prepare_two_lines_git(E, j)
        sh(["jj", "git", "init", "--colocate"], j, E.env)
        cases.append(Case(
            "combine", "jj new A B", setup=lambda: {},
            steps=lambda s: [Step("jj new", ["jj", "new", "line-a", "line-b"], j, E.env)],
            verify=lambda s: None if (j / path).read_text() == want else "content",
            teardown=lambda s: (sh(["jj", "abandon", "@"], j, E.env), sh(["jj", "new", "main"], j, E.env)),
        ))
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

    def git(self, *args: str, cwd: Path | None = None, check: bool = True):
        return sh(["git", *args], cwd or self.repo, self.env, check=check)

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


def _git_status_paths(out: str) -> set[str]:
    paths = set(re.findall(r"^\t(?:modified|new file|deleted|renamed|typechange):\s+(.+)$", out, re.M))
    if "Untracked files:" in out:
        paths.add("(untracked files listed)")
    return paths


def _git_diff_paths(out: str) -> set[str]:
    return set(re.findall(r"^diff --git a/(.+) b/\1$", out, re.M))


def _jj_status_paths(out: str) -> set[str]:
    return set(re.findall(r"^[MADRC] (.+)$", out, re.M))


def _jj_diff_paths(out: str) -> set[str]:
    return set(re.findall(r"^(?:Modified|Added|Removed) (?:regular|executable) file (.+):$", out, re.M))


def _vepo_diff_paths(out: str) -> set[str]:
    return set(re.findall(r"^--- a/(.+)$", out, re.M))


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

    return Lane(
        tool,
        status=lambda: run("status"),
        diff=lambda: run("diff"),
        check_status=lambda out, want: _same_paths(_git_status_paths(out), want),
        check_diff=lambda out, want: _same_paths(_git_diff_paths(out), want),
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
        diff=lambda: run("diff"),
        check_status=lambda out, want: _same_paths(_jj_status_paths(out) - phantom, want),
        check_diff=lambda out, want: _same_paths(_jj_diff_paths(out) - phantom, want),
        set_dirty=lambda dirty: write_edits(root, edits, dirty),
        settle=settle,
        chill=wm.restart if wm else (lambda: None),
        notes=notes,
    )


NO_DAEMON = "no daemon or cache to start: the same work as the clean state"


def scenario_everyday_changed(E: Env) -> list[Case]:
    """See what changed: `status` and `diff` with a clean tree, with edited files, and cold."""
    fx = E.fx
    edits = everyday_edits(E, 100)
    want = {p for p, _, _ in edits}
    lanes: list[Lane] = []

    g = E.copy("git")
    lanes.append(git_lane("git (single checkout)", g, E.env, edits, {
        "clean": "defaults: lstat of every tracked file, readdir of every directory",
        "edited": "defaults: full scan, then diff of the edited files",
        "cold": NO_DAEMON,
    }))

    t = E.copy("git-tuned")
    tuned = TunedGit(E, t)
    lanes.append(git_lane("git (tuned)", t, tuned.env, edits, {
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
        lanes.append(git_lane(f"git (tuned, sparse: {fx.sparse_dir}/)", sp, sparse.env, edits, {
            "clean": f"cone-mode sparse checkout of {fx.sparse_dir}/ only, sparse index, {sparse.label}",
            "edited": f"cone-mode sparse checkout of {fx.sparse_dir}/ only (not the whole tree)",
            "cold": "monitor restarted with no state; only the sparse cone is on disk",
        }, sparse))

    if shutil.which("jj"):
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

    v = E.copy("vepo")
    E.v(v, "init")
    E.v(v, "new", "work")
    batch = vepo_batch_file(E, "everyday-batch.json", edits)
    vrun = lambda *args: sh([E.vepo, *args], v, E.env).stdout  # noqa: E731

    def v_dirty(dirty: bool) -> None:
        E.v(v, "new", "work", "--force")
        if dirty:
            E.v(v, "edit", "work", "--batch", str(batch))

    def v_check_status(out: str, want_paths: set[str]) -> str | None:
        m = re.search(r"^\s+work\s+\S+\s+\((\d+) ops", out, re.M)
        if not m:
            return "Delta `work` not listed"
        return None if (int(m.group(1)) > 0) == bool(want_paths) else f"wrong op count: {m.group(1)}"

    lanes.append(Lane(
        "vepo",
        status=lambda: vrun("status"),
        diff=lambda: vrun("diff", "work"),
        check_status=v_check_status,
        check_diff=lambda out, want_paths: _same_paths(_vepo_diff_paths(out), want_paths),
        set_dirty=v_dirty,
        settle=lambda: vrun("status"),
        chill=lambda: None,
        notes={
            "clean": "reads the Delta store; never scans a working tree. `vepo status` lists Deltas and Slots, not paths",
            "edited": "the same edits recorded in a Delta with `vepo edit --batch`; `vepo diff` reads them back from the store",
            "cold": NO_DAEMON,
        },
    ))
    return lane_cases("", lanes, ["clean", "edited", "cold"], len(edits), want)


def ensure_history(fx: Fixture, pristine: Path) -> None:
    """Deepen the pinned fixture to `fx.history_depth` (the pristine checkout stays shallow)."""
    marker = pristine / ".git" / f"bench-history-{fx.history_depth}"
    if fx.history_depth > 1 and not marker.exists():
        sh(["git", "fetch", "-q", "--depth", str(fx.history_depth), "origin", fx.commit], pristine)
        marker.write_text("ok\n")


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
    ensure_history(fx, E.pristine)
    base = E.copy("history-base")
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

    g = E.copy("history-git", base)
    t = E.copy("history-git-tuned", base)
    tuned = TunedGit(E, t)
    j = None
    if shutil.which("jj"):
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
        n_commits = f"{commits:,} commits of history"
        for tool, root, env, note in (
            ("git (single checkout)", g, E.env, f"`git {' '.join(git_argv)}`; {n_commits}; defaults, no commit-graph"),
            ("git (tuned)", t, tuned.env, f"{what}; commit-graph with changed-path Bloom filters"),
        ):
            box: dict = {}
            cases.append(Case(
                name, tool, setup=lambda: {},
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

    cases.append(git_case("git (single checkout)", g, E.env, "write the files, `git add`, `git commit`"))
    t = E.copy("record-git-tuned")
    tuned = TunedGit(E, t)
    cases.append(git_case("git (tuned)", t, tuned.env, f"the same, with {tuned.label}", tuned))

    if shutil.which("jj"):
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

    g = E.copy("slot-git")
    lanes.append(git_lane("git (single checkout)", g, E.env, edits, plain))
    wt = E.work / "slot-git" / "wt"
    E.git(g, "worktree", "add", "-q", "--detach", str(wt), "main")
    lanes.append(git_lane("git worktree", wt, E.env, edits, plain))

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
        lines.append("| Tool | Median | p25–p75 | n | Result |")
        lines.append("|---|---:|---:|---:|---|")
        ok = [r for r in rows if r.get("median_ms") is not None]
        best = min((r["median_ms"] for r in ok), default=None)
        for r in rows:
            if r.get("na"):
                lines.append(f"| {r['tool']} | — | — | 0 | {r['na']} |")
                continue
            if r.get("median_ms") is None:
                lines.append(f"| {r['tool']} | — | — | 0 | FAILED: {r['failures'][0][:120] if r['failures'] else 'no samples'} |")
                continue
            ratio = "" if best is None or r["median_ms"] == best else f" ({r['median_ms'] / best:.1f}× best)"
            status = "ok" if not r["failures"] else f"{len(r['failures'])} failed"
            lines.append(f"| {r['tool']} | {r['median_ms']:.1f} ms{ratio} | {r['p25_ms']:.1f}–{r['p75_ms']:.1f} | {r['n']} | {status} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vepo", required=True)
    ap.add_argument("--repos", default="requests,vue")
    ap.add_argument("--scenarios", default=",".join(SCENARIOS),
                    help="comma-separated scenario names; `everyday` stands for " + ", ".join(EVERYDAY))
    ap.add_argument("--iterations", type=int, default=7)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--cache", default=str(Path.home() / ".cache" / "vepo-bench" / "fixtures"))
    ap.add_argument("--work", default=None, help="work directory (default: <out>/work)")
    ap.add_argument("--out", default="bench-results")
    ap.add_argument("--keep-work", action="store_true")
    args = ap.parse_args()

    vepo = Path(args.vepo).resolve()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    work = Path(args.work).resolve() if args.work else out / "work"
    scenarios = [s for name in args.scenarios.split(",") for s in GROUPS.get(name, [name])]
    results = []
    load, cpus = os.getloadavg()[0], os.cpu_count() or 1
    if load > cpus:
        print(f"warning: load average {load:.1f} on {cpus} CPUs; timings will be noisy", flush=True)
    meta = {"machine": machine(), "tools": tool_versions(str(vepo)), "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "iterations": args.iterations, "warmup": args.warmup}
    for repo_name in args.repos.split(","):
        fx = FIXTURES[repo_name]
        pristine = ensure_fixture(fx, Path(args.cache))
        meta.setdefault("fixtures", {})[repo_name] = {
            "url": fx.url, "head": sh(["git", "rev-parse", "HEAD"], pristine).stdout.strip(),
            "tracked_files": len(sh(["git", "ls-files"], pristine).stdout.splitlines()),
        }
        if any(s in EVERYDAY for s in scenarios):
            meta["tuned_git"] = {"config": TUNED_GIT_CONFIG, "fsmonitor": fsmonitor_kind(pristine)}
        for scen in scenarios:
            if repo_name == "linux" and scen == "open16":
                continue
            E = Env(fx, pristine, work, vepo)
            global DISK_ROOT
            DISK_ROOT = E.work
            print(f"[{repo_name}] {scen} ...", flush=True)
            try:
                cases = SCENARIOS[scen](E)
            except Exception as exc:  # noqa: BLE001
                results.append({"repo": repo_name, "scenario": scen, "tool": "(setup)", "n": 0, "failures": [str(exc)[:800]]})
                print(f"  setup failed: {exc}", flush=True)
                E.clove_cleanup()
                E.cleanup()
                if not args.keep_work:
                    shutil.rmtree(E.work, ignore_errors=True)
                continue
            run_cases(cases, args.iterations, args.warmup)
            for c in cases:
                r = summarize(c)
                r["repo"] = repo_name
                results.append(r)
                med = f"{r['median_ms']:.1f} ms" if r.get("median_ms") is not None else ("n/a" if c.na else "FAILED")
                print(f"  {c.tool:34s} {med:>12s}  {('; '.join(c.failures))[:160]}", flush=True)
            (out / "results.json").write_text(json.dumps({"meta": meta, "results": results}, indent=2))
            E.clove_cleanup()
            E.cleanup()
            if not args.keep_work:
                shutil.rmtree(E.work, ignore_errors=True)
    try:
        meta["loadavg_end"] = os.getloadavg()
    except OSError:
        pass
    meta["uptime_end"] = uptime()
    (out / "results.json").write_text(json.dumps({"meta": meta, "results": results}, indent=2))
    (out / "results.md").write_text(render_markdown(results))
    print(f"\nwrote {out / 'results.json'} and {out / 'results.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
