#!/usr/bin/env python3
"""N lines of work that each need a new directory and a passing build at the same time.

Phase 1 (cold): all N lines start at the same instant; each allocates its directory and builds
until the built binary's output matches an independently built reference for that line.
Phase 2 (steady): each line makes ITERS further edit-and-build iterations, all lines concurrent,
each verified the same way.

Standalone: needs only git, cargo, a vepo binary, sccache and a ripgrep fixture clone.
Every method's build output is on the filesystem of --out (vepo's via --vepo-home).
Cargo job settings are the default for every method (no -j, no CARGO_BUILD_JOBS).
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import uuid

BASE = "4649aa9700619f94cf9c66876e9549d83420e16c"  # ripgrep 14.1.1
CORE = "crates/core/flags/hiargs.rs"
CORE_MSG = "ripgrep requires at least one pattern to execute a search"
PRINTER = "crates/printer/src/standard.rs"
PRINTER_MSG = "binary file matches (found"
GLOB = "crates/globset/src/lib.rs"
GLOB_MSG = "unclosed character class; missing ']'"
# (path, anchor that occurs exactly once in the base text, replacement template)
SITES = [(CORE, CORE_MSG, CORE_MSG + " [{t}]"),
         (PRINTER, PRINTER_MSG, "binary file matches [{t}] (found"),
         (GLOB, GLOB_MSG, "unclosed character class [{t}]; missing ']'")]
TAG_RE = re.compile(rb"\[(L\dv\d|prev\d)\]")
MAX_LINES = 8
GIT_ID = ["-c", "user.name=bench", "-c", "user.email=bench@example.invalid"]
METHODS = ("wt-plain",       # (a) N worktrees, empty target/
           "wt-reflink",     # (b) each target/ seeded by cp -a --reflink=auto from a warm primary checkout
           "wt-shared",      # (c) one CARGO_TARGET_DIR for all N, warm from the primary checkout
           "wt-sccache",     # (d) RUSTC_WRAPPER=sccache, warm cache, own target/ each
           "slot-fresh",     # (e) N Slots, every per-Slot target emptied, no host target/
           "slot-seeded",    # (f) N Slots, emptied, host checkout has a warm target/ (vepo seeds)
           "slot-leftover",  # (g) N Slots whose per-Slot targets were left by N previous lines of work
           "wt-retained")    # extra: Git analogue of (g), N retained worktrees that built a previous line
BUILD_COMMS = {"cargo", "rustc", "sccache", "ld", "cc", "collect2", "rust-lld", "ld.lld", "git", "cp", "rg", "as"}


def sh(cwd, *cmd, env=None, check=True):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))} rc={p.returncode}\n{p.stderr.decode(errors='replace')[-1500:]}")
    return p


def ms(start):
    return round((time.perf_counter() - start) * 1000, 3)


def cpu_busy_s():
    f = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:9]]
    return (sum(f) - f[3] - f[4]) / os.sysconf("SC_CLK_TCK")


def children_cpu_s():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def mem_available_mb():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) / 1024
    return None


class Sampler(threading.Thread):
    """Every 0.2 s: summed RSS of build processes and of vepo processes, system-wide."""

    def __init__(self):
        super().__init__(daemon=True)
        self.stop, self.phase, self.peaks, self.page = threading.Event(), None, {}, os.sysconf("SC_PAGE_SIZE")
        self.last = {}

    def scan(self):
        build = vepo = 0
        nvepo = 0
        for pid in os.listdir("/proc"):
            if not pid.isdigit():
                continue
            try:
                comm = Path(f"/proc/{pid}/comm").read_text().strip()
                if comm == "vepo" or comm in BUILD_COMMS or comm.startswith("build-script"):
                    rss = int(Path(f"/proc/{pid}/statm").read_text().split()[1]) * self.page / 1e6
                    if comm == "vepo":
                        vepo += rss
                        nvepo += 1
                    else:
                        build += rss
            except (OSError, ValueError, IndexError):
                continue
        return dict(build_mb=build, vepo_mb=vepo, total_mb=build + vepo, vepo_procs=nvepo,
                    sys_used_mb=-(mem_available_mb() or 0))

    def run(self):
        while not self.stop.wait(0.2):
            if self.phase is None:
                continue
            now = self.scan()
            self.last = now
            peak = self.peaks.setdefault(self.phase, dict(now))
            for key, value in now.items():
                peak[key] = max(peak[key], value)


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def summarize(data):
    out = {}
    for n in data["ns"]:
        for method in data["methods"]:
            runs = [r for r in data["runs"] if r["method"] == method and r["n"] == n and not r["warmup"]]
            if not runs:
                continue
            ok = [r for r in runs if not r.get("error")]
            row = dict(total=len(runs), ok=len(ok), errors=[r["error"] for r in runs if r.get("error")])

            def stat(name, values):
                values = [v for v in values if v is not None]
                row[name] = med(values)
                row[name + "_range"] = [min(values, default=None), max(values, default=None)]
            for key in ("cold_wall_ms", "cold_cpu_s", "steady_wall_ms", "steady_cpu_s", "target_mb",
                        "target_exclusive_mb", "extra_cache_mb", "lease_rss_end_mb", "teardown_ms"):
                stat(key, [r.get(key) for r in ok])
            for phase in ("cold", "steady"):
                for key in ("build_mb", "vepo_mb", "total_mb", "sys_used_delta_mb"):
                    stat(f"{phase}_{key}", [r.get("mem", {}).get(phase, {}).get(key) for r in ok])
            lines = [line for r in ok for line in r["lines"]]
            stat("line_cold_ms", [line["cold"].get("pass_ms") for line in lines])
            stat("alloc_ms", [line["cold"].get("alloc_ms") for line in lines])
            stat("cold_build_ms", [line["cold"].get("build_ms") for line in lines])
            stat("compiled", [line["cold"].get("compiled") for line in lines])
            row["blocked_cold"] = sum(bool(line["cold"].get("blocked")) for line in lines)
            row["blocking_messages"] = sorted({m for line in lines for m in line["cold"].get("blocking", [])}
                                              | {m for line in lines for s in line.get("steady", [])
                                                 for m in s.get("blocking", [])})
            steps = [s for line in lines for s in line.get("steady", [])]
            stat("step_pass_ms", [s.get("pass_ms") for s in steps])
            stat("step_edit_ms", [s.get("edit_ms") for s in steps])
            stat("step_build_ms", [s.get("build_ms") for s in steps])
            stat("line_steady_ms", [line.get("steady_ms") for line in lines])
            row["blocked_steady"] = sum(bool(s.get("blocked")) for s in steps)
            row["steps"] = len(steps)
            out[f"{n}/{method}"] = row
    return out


def report(data):
    s = summarize(data)

    def f(v, digits=0):
        return "—" if v is None else f"{v:,.{digits}f}"

    def rng(row, key, digits=0):
        lo, hi = row[key + "_range"]
        return "—" if row[key] is None else f"{f(row[key], digits)} ({f(lo, digits)}–{f(hi, digits)})"
    lines = ["# Concurrent lines of work on ripgrep 14.1.1", "",
             f"{data['tools']['vepo']} (binary sha256 {data['vepo_sha256'][:12]}), harness {data['harness_sha256'][:12]}, "
             f"{data['tools']['cargo']}, {data['tools']['git']}, {data['machine']['platform']}, {data['machine']['cpus']} CPUs. "
             f"{data['rounds']} measured rounds after {data['warmup']} discarded per (method, N), method order rotated. "
             f"{data['iters']} steady-state iterations per line. Times are ms, medians with (min–max) over measured "
             "rounds (wall, CPU) or over all lines/steps of those rounds (per line, per step). "
             "Cargo jobs: default for every method. A run counts only if every line verified.", "",
             f"Filesystems: work {data['work_fs']}, Slot build output {data.get('slot_target_fs')} at "
             f"`{data.get('slot_target_root')}`, shared target {data.get('shared_fs')}, sccache cache {data['work_fs']}.", ""]
    for n in data["ns"]:
        rows = [(m, s[f"{n}/{m}"]) for m in data["methods"] if f"{n}/{m}" in s]
        if not rows:
            continue
        lines += [f"## N = {n}", "", "### Cold start: allocate and build until verified", "",
                  "| Method | Runs passed | Wall until all N pass | Per line, start to pass | Allocate | First build | "
                  "Crates compiled per line | CPU s | Builds that waited on a build-directory lock |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m, r in rows:
            lines.append(f"| {m} | {r['ok']}/{r['total']} | {rng(r, 'cold_wall_ms')} | {rng(r, 'line_cold_ms')} | "
                         f"{rng(r, 'alloc_ms')} | {rng(r, 'cold_build_ms')} | {rng(r, 'compiled')} | "
                         f"{rng(r, 'cold_cpu_s', 1)} | {r['blocked_cold']} |")
        lines += ["", f"### Steady state: {data['iters']} edit-and-build iterations per line, all lines concurrent", "",
                  "| Method | Runs passed | Wall until all lines finish | Per line, all iterations | Per iteration to pass | "
                  "of which edit+record | of which build | CPU s | Builds that waited on a build-directory lock |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m, r in rows:
            lines.append(f"| {m} | {r['ok']}/{r['total']} | {rng(r, 'steady_wall_ms')} | {rng(r, 'line_steady_ms')} | "
                         f"{rng(r, 'step_pass_ms')} | {rng(r, 'step_edit_ms', 1)} | {rng(r, 'step_build_ms')} | "
                         f"{rng(r, 'steady_cpu_s', 1)} | {r['blocked_steady']}/{r['steps']} |")
        lines += ["", "### Memory and disk", "",
                  "Peak RSS is the largest 0.2 s sample of summed RSS (shared pages counted once per process). "
                  "Build processes: cargo, rustc, linker, build scripts, sccache, git. vepo processes: leases and CLI calls. "
                  "Disk is build output after the steady phase: apparent bytes, and bytes not shared with any other file "
                  "(btrfs exclusive).", "",
                  "| Method | Cold peak build RSS MB | Cold peak vepo RSS MB | Steady peak build RSS MB | "
                  "Steady peak vepo RSS MB | vepo RSS at end MB | Build output MB | Exclusive MB | Other cache MB |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for m, r in rows:
            lines.append(f"| {m} | {rng(r, 'cold_build_mb')} | {f(r['cold_vepo_mb'], 1)} | {rng(r, 'steady_build_mb')} | "
                         f"{f(r['steady_vepo_mb'], 1)} | {f(r['lease_rss_end_mb'], 1)} | {f(r['target_mb'])} | "
                         f"{f(r['target_exclusive_mb'])} | {f(r['extra_cache_mb'])} |")
        lines.append("")
    if data.get("prep"):
        lines += ["## One-time preparation (not part of any row)", ""]
        lines += [f"- {k}: {json.dumps(v)}" for k, v in data["prep"].items()]
    failed = [r for r in data["runs"] if r.get("error")]
    lines += ["", f"## Failed runs: {len(failed)} of {len(data['runs'])} (warmups included)", ""]
    lines += [f"- {r['method']} N={r['n']} round {r['round']}{' (warmup)' if r['warmup'] else ''}: {r['error'][:600]}"
              for r in failed]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report", type=Path, help="only re-render results.md from this results.json")
    p.add_argument("--vepo", type=Path)
    p.add_argument("--fixture", type=Path, help="a git clone that contains ripgrep 14.1.1")
    p.add_argument("--out", type=Path)
    p.add_argument("--vepo-home", type=Path, help="HOME for vepo processes; must be on the same filesystem as --out")
    p.add_argument("--sccache", default="sccache")
    p.add_argument("--ns", default="1,2,4,8")
    p.add_argument("--methods", default=",".join(METHODS))
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--warmup", type=int, default=1)
    p.add_argument("--iters", type=int, default=5)
    p.add_argument("--sabotage", choices=("expected", "skip-edit"),
                   help="smoke test: the run MUST fail. expected = line 0 is checked against line 1's reference; "
                        "skip-edit = line 0 skips its second steady edit (and the source check for it)")
    p.add_argument("--keep", action="store_true")
    p.add_argument("--vepo-trace", action="store_true",
                   help="diagnostic only: set VEPO_SLOT_TRACE=1 and keep the stderr of every timed `slot create`")
    args = p.parse_args()
    if args.report:
        data = json.loads(args.report.read_text())
        (args.report.parent / "results.md").write_text(report(data))
        print(report(data))
        return 0
    ns = [int(x) for x in args.ns.split(",")]
    methods = args.methods.split(",")
    if set(methods) - set(METHODS) or max(ns) > MAX_LINES or not 1 <= args.iters <= 5:
        p.error("unknown method, N above 8 or iters outside 1..5")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    work = out / "work"
    work.mkdir()
    vepo = args.vepo.resolve()
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("VEPO_", "SCCACHE_")) and k not in (
               "CARGO_TARGET_DIR", "RUSTC_WRAPPER", "CARGO_INCREMENTAL", "CARGO_BUILD_JOBS",
               "CARGO_BUILD_RUSTC_WRAPPER", "RUSTFLAGS", "MAKEFLAGS")}
    (work / "gitconfig").write_text("[user]\n\tname = bench\n\temail = bench@example.invalid\n[init]\n\tdefaultBranch = main\n"
                                    "[core]\n\thooksPath = /dev/null\n")
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(work / "gitconfig"), VEPO_NO_SHIM="1", VEPO_LAZY_SLOT="0",
               CARGO_TERM_COLOR="never")
    vhome = args.vepo_home.resolve()
    if vhome.exists() and any(vhome.iterdir()):
        raise RuntimeError(f"{vhome} is not empty")
    vhome.mkdir(parents=True, exist_ok=True)
    venv_base = dict(env, HOME=str(vhome))
    if args.vepo_trace:
        venv_base["VEPO_SLOT_TRACE"] = "1"
    setup_pool = work / "pool-setup"

    def pool_env(pool):
        return dict(venv_base, VEPO_SKELETON_DIR=str(pool / "skeletons"), VEPO_CACHE_DIR=str(pool / "cache"),
                    VEPO_INDEX_DIR=str(pool / "index"), VEPO_DEP_CACHE_DIR=str(pool / "deps"))

    def git(cwd, *cmd, extra=None, check=True):
        return sh(cwd, "git", *GIT_ID, *cmd, env=dict(env, **(extra or {})), check=check).stdout.decode()

    def shared_checkout(source, dest):
        objects = (source / ".git/objects").resolve(strict=True)
        sh(work, "git", "init", "-q", dest, env=env)
        (dest / ".git/objects/info/alternates").write_text(str(objects) + "\n")
        if (source / ".git/shallow").is_file():
            shutil.copyfile(source / ".git/shallow", dest / ".git/shallow")

    def fstype(path):
        return sh(work, "stat", "-f", "-c", "%T", path).stdout.decode().strip()

    def du_mb(*paths):
        paths = [os.path.realpath(x) for x in paths if os.path.isdir(os.path.realpath(x))]
        if not paths:
            return 0.0
        return sum(int(line.split()[0]) for line in sh(work, "du", "-sb", *paths).stdout.decode().splitlines()) / 1e6

    def exclusive_mb(*paths):
        """Bytes referenced only from inside these directories taken together (btrfs)."""
        paths = [os.path.realpath(x) for x in paths if os.path.isdir(os.path.realpath(x))]
        if not paths:
            return 0.0
        sh(work, "sync")
        q = sh(work, "btrfs", "filesystem", "du", "-s", "--raw", *paths, check=False)
        if q.returncode:
            return None
        # Per-directory exclusive, summed: extents shared with any other file count for neither side.
        return sum(int(line.split()[1]) for line in q.stdout.decode().splitlines()[1:]) / 1e6

    # --- repositories -------------------------------------------------------------------------
    repo = work / "host" / "ripgrep"  # the vepo host repository; HEAD never moves
    repo.parent.mkdir()
    shared_checkout(args.fixture.resolve(), repo)
    git(repo, "checkout", "-qf", "--detach", BASE)
    sh(repo, vepo, "init", env=pool_env(setup_pool))
    if git(repo, "status", "--porcelain").strip():
        raise RuntimeError("vepo init left the host checkout dirty")
    gitside = work / "gitside"
    shared_checkout(repo, gitside)
    base_text = {path: git(gitside, "show", f"{BASE}:{path}") for path, _, _ in SITES}
    for path, anchor, _ in SITES:
        if base_text[path].count(anchor) != 1:
            raise RuntimeError(f"anchor must occur once in {path}")

    def tags_of(i, k):
        """Site index -> tag currently applied for line i at version k. Step k edits site k % 3."""
        result = {}
        for step in range(k + 1):
            result[step % 3] = f"L{i}v{step}"
        return result

    def texts_of(tags):
        return {path: base_text[path].replace(anchor, template.format(t=tags[s])) if s in tags else base_text[path]
                for s, (path, anchor, template) in enumerate(SITES)}

    texts = {(i, k): texts_of(tags_of(i, k)) for i in range(MAX_LINES) for k in range(args.iters + 1)}
    prev_texts = {i: texts_of({0: f"prev{i}"}) for i in range(MAX_LINES)}

    def commit_texts(name, files):
        with tempfile.TemporaryDirectory() as tmp:
            index = dict(GIT_INDEX_FILE=str(Path(tmp) / "index"))
            git(gitside, "read-tree", BASE, extra=index)
            for path, text in files.items():
                blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=gitside, env=env, input=text.encode(),
                                      check=True, stdout=subprocess.PIPE).stdout.decode().strip()
                mode = git(gitside, "ls-tree", BASE, path).split()[0]
                git(gitside, "update-index", "--cacheinfo", f"{mode},{blob},{path}", extra=index)
            tree = git(gitside, "write-tree", extra=index).strip()
        return git(gitside, "commit-tree", tree, "-p", BASE, "-m", name).strip()

    commits = {i: commit_texts(f"line {i} v0", texts[(i, 0)]) for i in range(MAX_LINES)}
    prev_commits = {i: commit_texts(f"previous line {i}", prev_texts[i]) for i in range(MAX_LINES)}

    probe_dir = work / "probe"
    probe_dir.mkdir()
    (probe_dir / "text.txt").write_text("needle\n")
    (probe_dir / "bin.dat").write_bytes(b"needle\0x\n")

    def build(root, benv=None):
        err = sh(root, "cargo", "build", "--locked", "--offline", env=dict(env, **(benv or {}))).stderr.decode(errors="replace")
        return dict(compiled=sum(line.strip().startswith("Compiling") for line in err.splitlines()),
                    blocked=any("Blocking" in line and "package cache" not in line for line in err.splitlines()),
                    blocked_pkg_cache="package cache" in err,
                    blocking=sorted({line.strip() for line in err.splitlines() if "Blocking" in line}))

    def probe(target):
        rg = Path(target) / "debug/rg"
        result = b""
        for cmd in ([rg], [rg, "-g", "[", "needle", "text.txt"], [rg, "needle", "bin.dat"]):
            q = sh(probe_dir, *cmd, env=env, check=False)
            result += q.stdout + q.stderr
        return result

    def verify_files(root, files):
        for path, text in files.items():
            if (Path(root) / path).read_text() != text:
                raise RuntimeError(f"wrong source text in {path}")

    # --- independent reference: one private worktree, every state built alone, in sequence ------
    started = time.perf_counter()
    reference = work / "reference"
    git(gitside, "worktree", "add", "-q", "--detach", reference, BASE)
    sh(reference, "cargo", "fetch", "--locked", "-q", env=env)
    expected = {}
    for i in range(max(ns) if not args.sabotage else max(max(ns), 2)):
        for k in range(args.iters + 1):
            for path, text in texts[(i, k)].items():
                if (reference / path).read_text() != text:
                    (reference / path).write_text(text)
            build(reference)
            output = probe(reference / "target")
            want = {t.encode() for t in tags_of(i, k).values()}
            if set(TAG_RE.findall(output)) != want:
                raise RuntimeError(f"reference output for line {i} v{k} does not carry exactly {sorted(want)}")
            expected[(i, k)] = output
    if len(set(expected.values())) != len(expected):
        raise RuntimeError("states are not distinguishable by output")
    reference_ms = ms(started)
    git(gitside, "worktree", "remove", "--force", reference)
    true_expected = dict(expected)
    if args.sabotage == "expected":
        for k in range(args.iters + 1):
            expected[(0, k)] = true_expected[(1, k)]

    def check(output, i, k):
        if output != expected[(i, k)]:
            found = sorted({t.decode() for t in TAG_RE.findall(output)})
            raise RuntimeError(f"line {i} v{k}: output does not match the reference; tags in output {found}, "
                               f"expected {sorted(tags_of(i, k).values())}")

    # --- one-time preparation -------------------------------------------------------------------
    def timed_build(root, benv=None):
        start = time.perf_counter()
        info = build(root, benv)
        return dict(ms=ms(start), crates_compiled=info["compiled"])

    prep = {}
    primary, host_store = work / "primary", work / "host-target-store"
    shared, shared_pristine = work / "shared-target", work / "shared-target-pristine"
    sccache_env = dict(RUSTC_WRAPPER=str(args.sccache), SCCACHE_DIR=str(work / "sccache"), SCCACHE_IDLE_TIMEOUT="0",
                       SCCACHE_CACHE_SIZE="20G")
    slot_root = None
    data = dict(machine=dict(platform=platform.platform(), cpus=os.cpu_count(),
                             mem_gb=round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9, 1)),
                tools=dict(vepo=sh(work, vepo, "--version", env=env).stdout.decode().strip(),
                           cargo=sh(work, "cargo", "--version", env=env).stdout.decode().strip(),
                           rustc=sh(work, "rustc", "--version", env=env).stdout.decode().strip(),
                           git=sh(work, "git", "--version", env=env).stdout.decode().strip()),
                vepo_sha256=hashlib.sha256(vepo.read_bytes()).hexdigest(),
                harness_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                base=BASE, ns=ns, methods=methods, rounds=args.rounds, warmup=args.warmup, iters=args.iters,
                sabotage=args.sabotage, cargo_jobs="default (no -j, CARGO_BUILD_JOBS unset) for every method",
                work_fs=fstype(work), vepo_home=str(vhome), reference_ms=reference_ms, prep=prep,
                expected={f"{i}/{k}": hashlib.sha256(x).hexdigest() for (i, k), x in true_expected.items()}, runs=[])

    def sccache_stats():
        raw = json.loads(sh(work, args.sccache, "--show-stats", "--stats-format", "json",
                            env=dict(env, **sccache_env)).stdout)["stats"]

        def total(key):
            return sum((raw.get(key) or {}).get("counts", {}).values())
        return dict(requests=raw.get("compile_requests"), hits=total("cache_hits"), misses=total("cache_misses"),
                    not_cached=raw.get("not_cached"))

    if set(methods) & {"wt-reflink", "wt-shared"}:
        git(gitside, "worktree", "add", "-q", "--detach", primary, BASE)
    if "wt-reflink" in methods:
        prep["wt-reflink"] = dict(what="cold build in the primary checkout (base commit); its target/ is the copy source",
                                  **timed_build(primary), target_mb=du_mb(primary / "target"))
    if "wt-shared" in methods:
        shared.mkdir()
        prep["wt-shared"] = dict(what="cold build from the primary checkout into the shared CARGO_TARGET_DIR; a reflink "
                                 "snapshot of that state is restored before every run",
                                 **timed_build(primary, dict(CARGO_TARGET_DIR=str(shared))))
        sh(work, "cp", "-a", "--reflink=auto", shared, shared_pristine, env=env)
        data["shared_fs"] = fstype(shared)
    if "wt-sccache" in methods:
        sh(work, args.sccache, "--stop-server", env=dict(env, **sccache_env), check=False)
        sh(work, args.sccache, "--start-server", env=dict(env, **sccache_env))
        data["tools"]["sccache"] = sh(work, args.sccache, "--version", env=env).stdout.decode().strip()
        scratch = work / "prime-sccache"
        git(gitside, "worktree", "add", "-q", "--detach", scratch, BASE)
        prep["wt-sccache"] = dict(what="cold build with the sccache wrapper and an empty cache in a scratch worktree "
                                  "(base commit) that is then deleted", **timed_build(scratch, sccache_env),
                                  stats=sccache_stats(), cache_mb=du_mb(work / "sccache"))
        git(gitside, "worktree", "remove", "--force", scratch)

    def vepo_procs():
        return int(Sampler().scan()["vepo_procs"])

    def wait_quiet(limit=20):
        """Wait for stray vepo processes (leases, seeders, pruners) to exit. Returns how many remain."""
        deadline = time.time() + limit
        while time.time() < deadline and vepo_procs():
            time.sleep(0.25)
        return vepo_procs()

    def wipe_slot_targets():
        if slot_root and slot_root.is_dir():
            for entry in slot_root.iterdir():
                if entry.is_dir() and not entry.is_symlink():
                    shutil.rmtree(entry)
                else:
                    entry.unlink()

    if any(m.startswith("slot") for m in methods):
        venv = pool_env(setup_pool)
        sh(repo, vepo, "new", "finder", env=venv)
        root = Path(sh(repo, vepo, "slot", "create", "finder", env=venv).stdout.decode().strip())
        link = root / "target"
        if not link.is_symlink():
            raise RuntimeError("this vepo does not link a Slot target")
        slot_root = Path(os.readlink(link)).parent
        data["finder"] = dict(slot_dir=str(root), target=os.readlink(link), slot_fs=fstype(root),
                              source_nlink=os.stat(root / CORE).st_nlink,
                              vepo_process_comms=sorted({Path(f"/proc/{x}/comm").read_text().strip()
                                                         for x in os.listdir("/proc") if x.isdigit()
                                                         and os.path.exists(f"/proc/{x}/comm")
                                                         and "vepo" in Path(f"/proc/{x}/comm").read_text()}))
        sh(repo, vepo, "slot", "remove", "finder", env=venv)
        sh(repo, vepo, "drop", "finder", env=venv)
        data["slot_target_root"], data["slot_target_fs"] = str(slot_root), fstype(slot_root)
        data["vepo_procs_after_remove"] = wait_quiet()
        wipe_slot_targets()
        shutil.rmtree(setup_pool, ignore_errors=True)
    if "slot-seeded" in methods:
        prep["slot-seeded"] = dict(what="cold build in the vepo host checkout (base commit); its target/ is present only "
                                   "while a slot-seeded run is prepared and running", **timed_build(repo))
        if git(repo, "status", "--porcelain").strip():
            raise RuntimeError("host target/ shows up in git status")
        prep["slot-seeded"]["target_mb"] = du_mb(repo / "target")
        (repo / "target").rename(host_store)

    def record():
        tmp = out / "results.json.tmp"
        tmp.write_text(json.dumps(data, indent=1) + "\n")
        tmp.replace(out / "results.json")
        (out / "results.md").write_text(report(data))

    prefix = "cb" + uuid.uuid4().hex[:6] + "-"

    def run(method, n, rnd):
        tag = f"{method}-n{n}-r{rnd}"
        is_vepo = method.startswith("slot")
        pool = work / f"pool-{tag}"
        venv = pool_env(pool)
        benv = sccache_env if method == "wt-sccache" else dict(CARGO_TARGET_DIR=str(shared)) if method == "wt-shared" else {}
        lines = [dict(i=i, root=str(work / f"dir-{tag}-L{i}"), ref=f"{prefix}{tag}-L{i}", cold={}, steady=[])
                 for i in range(n)]
        row = dict(method=method, n=n, round=rnd, warmup=rnd < args.warmup, lines=lines)
        sampler = Sampler()
        sampler.start()

        def v(*cmd, check=True):
            return sh(repo, vepo, *cmd, env=venv, check=check).stdout.decode().strip()

        def target_of(line):
            return shared if method == "wt-shared" else Path(line["root"]) / "target"

        def cleanup():
            for line in lines:
                if is_vepo:
                    v("slot", "remove", line["ref"], check=False)
                    v("drop", line["ref"], check=False)
                elif Path(line["root"]).exists():
                    git(gitside, "worktree", "remove", "--force", line["root"], check=False)
            if is_vepo:
                row["vepo_procs_after_teardown"] = wait_quiet()
                shutil.rmtree(pool, ignore_errors=True)
                if (repo / "target").is_dir() and not host_store.exists():
                    (repo / "target").rename(host_store)
                wipe_slot_targets()
            git(gitside, "worktree", "prune", check=False)

        try:
            # ---- untimed preparation ----
            if method == "wt-shared":
                shutil.rmtree(shared)
                sh(work, "cp", "-a", "--reflink=auto", shared_pristine, shared, env=env)
            if method == "wt-sccache":
                sh(work, args.sccache, "--zero-stats", env=dict(env, **sccache_env))
            if method == "wt-retained":
                made = []
                for line in lines:
                    git(gitside, "worktree", "add", "-q", "--detach", line["root"], prev_commits[line["i"]])
                    if made:
                        sh(work, "cp", "-a", "--reflink=auto", Path(made[0]) / "target", Path(line["root"]) / "target", env=env)
                    made.append(line["root"])
                    line["prev_build"] = timed_build(line["root"])
                    if set(TAG_RE.findall(probe(target_of(line)))) != {f"prev{line['i']}".encode()}:
                        raise RuntimeError("previous line of work did not build as intended")
            if is_vepo:
                wipe_slot_targets()
                if (repo / "target").exists():
                    raise RuntimeError("host target/ present before preparation")
                if method == "slot-seeded":
                    host_store.rename(repo / "target")
                if method == "slot-leftover":
                    previous = []
                    for i in range(n):
                        ref = f"{prefix}{tag}-P{i}"
                        v("new", ref)
                        v("edit", ref, CORE, "--replace", CORE_MSG, "--with", SITES[0][2].format(t=f"prev{i}"))
                        root = Path(v("slot", "create", ref))
                        info = dict(ref=ref, slot_dir=str(root), target=os.readlink(root / "target"), **timed_build(root))
                        if set(TAG_RE.findall(probe(root / "target"))) != {f"prev{i}".encode()}:
                            raise RuntimeError("previous line of work did not build as intended")
                        previous.append(info)
                    for info in previous:
                        v("slot", "remove", info["ref"])
                    v("drop", *[info["ref"] for info in previous])
                    row["previous_lines"] = previous
                    row["vepo_procs_after_previous"] = wait_quiet()
                for line in lines:
                    v("new", line["ref"])
                    v("edit", line["ref"], CORE, "--replace", CORE_MSG, "--with", SITES[0][2].format(t=f"L{line['i']}v0"))
                row["slot_targets_before_mb"] = {x.name: round(du_mb(x), 1) for x in sorted(slot_root.iterdir())
                                                 if x.is_dir()} if slot_root.is_dir() else {}
            row["vepo_procs_at_start"] = vepo_procs()

            def cold(line):
                i, r = line["i"], line["cold"]
                root = Path(line["root"])
                start = time.perf_counter()
                if is_vepo:
                    created = sh(repo, vepo, "slot", "create", line["ref"], env=venv)
                    root = Path(created.stdout.decode().strip())
                    line["root"] = str(root)
                    if args.vepo_trace:
                        r["alloc_stderr"] = created.stderr.decode(errors="replace")[-6000:]
                elif method == "wt-retained":
                    git(root, "checkout", "-q", "--detach", commits[i])
                else:
                    git(gitside, "worktree", "add", "-q", "--detach", root, commits[i])
                    if method == "wt-reflink":
                        seed = time.perf_counter()
                        sh(work, "cp", "-a", "--reflink=auto", primary / "target", root / "target", env=env)
                        r["seed_ms"] = ms(seed)
                r["alloc_ms"] = ms(start)
                if is_vepo:
                    link = root / "target"
                    r["target_link"] = os.readlink(link) if link.is_symlink() else None
                    r["source_nlink"] = os.stat(root / CORE).st_nlink
                verify_files(root, texts[(i, 0)])
                start = time.perf_counter()
                r.update(build(root, benv))
                r["build_ms"] = ms(start)
                start = time.perf_counter()
                output = probe(target_of(line))
                r["probe_ms"] = ms(start)
                r["pass_ms"] = ms(t0[0])
                check(output, i, 0)

            def steady(line):
                i, root = line["i"], Path(line["root"])
                for k in range(1, args.iters + 1):
                    step = dict(k=k)
                    line["steady"].append(step)
                    start = time.perf_counter()
                    path = SITES[k % 3][0]
                    skip = args.sabotage == "skip-edit" and i == 0 and k == 2
                    if not skip:
                        (root / path).write_text(texts[(i, k)][path])
                    if is_vepo:
                        v("slot", "sync", line["ref"])
                    else:
                        git(root, "commit", "-qam", f"line {i} v{k}", check=not skip)
                    step["edit_ms"] = ms(start)
                    if not skip:
                        verify_files(root, texts[(i, k)])
                    mark = time.perf_counter()
                    step.update(build(root, benv))
                    step["build_ms"] = ms(mark)
                    mark = time.perf_counter()
                    output = probe(target_of(line))
                    step["probe_ms"] = ms(mark)
                    step["pass_ms"] = ms(start)
                    check(output, i, k)
                line["steady_ms"] = ms(t0[0])

            def phase(name, body):
                go, t0[0] = threading.Event(), None

                def wrapped(line):
                    go.wait()
                    try:
                        body(line)
                    except Exception as error:  # noqa: BLE001
                        line[name + "_error"] = str(error)[:1500]
                threads = [threading.Thread(target=wrapped, args=(line,)) for line in lines]
                for t in threads:
                    t.start()
                time.sleep(0.3)
                base_used = -(mem_available_mb() or 0)
                cpu, child = cpu_busy_s(), children_cpu_s()
                sampler.phase = name
                t0[0] = time.perf_counter()
                go.set()
                for t in threads:
                    t.join()
                row[name + "_wall_ms"] = ms(t0[0])
                row[name + "_cpu_s"] = round(cpu_busy_s() - cpu, 2)
                row[name + "_children_cpu_s"] = round(children_cpu_s() - child, 2)
                sampler.phase = None
                time.sleep(0.25)
                peak = sampler.peaks.get(name, {})
                if peak:
                    peak["sys_used_delta_mb"] = peak.pop("sys_used_mb") - base_used
                row.setdefault("mem", {})[name] = {k: round(x, 1) for k, x in peak.items()}
                errors = [f"L{line['i']}: {line[name + '_error']}" for line in lines if line.get(name + "_error")]
                if errors:
                    raise RuntimeError(f"{name}: " + " | ".join(errors))

            t0 = [None]
            phase("cold", cold)
            phase("steady", steady)

            # ---- untimed checks and measurements ----
            for line in lines:
                i, root = line["i"], Path(line["root"])
                final = texts[(i, args.iters)]
                if is_vepo:
                    for s, (path, _, _) in enumerate(SITES):
                        want = tags_of(i, args.iters).get(s)
                        if want and f"[{want}]" not in v("read", line["ref"], path):
                            raise RuntimeError(f"Delta {line['ref']} did not record {want} in {path}")
                else:
                    for path, text in final.items():
                        if git(root, "show", f"HEAD:{path}") != text:
                            raise RuntimeError(f"HEAD of line {i} did not record {path}")
            row["recorded_ok"] = True
            if is_vepo:
                end = sampler.scan()
                row["lease_rss_end_mb"], row["vepo_procs_at_end"] = round(end["vepo_mb"], 1), end["vepo_procs"]
            targets = sorted({os.path.realpath(target_of(line)) for line in lines})
            row["target_dirs"] = targets
            row["target_mb"] = round(du_mb(*targets), 1)
            exclusive = exclusive_mb(*targets)
            row["target_exclusive_mb"] = None if exclusive is None else round(exclusive, 1)
            if method == "wt-sccache":
                row["sccache"] = sccache_stats()
                row["extra_cache_mb"] = round(du_mb(work / "sccache"), 1)
            start = time.perf_counter()
            cleanup()
            row["teardown_ms"] = ms(start)
        except Exception as error:  # noqa: BLE001
            row["error"] = str(error)[:3000]
            print("FAILED", tag, row["error"], flush=True)
            try:
                cleanup()
            except Exception as again:  # noqa: BLE001
                row["cleanup_error"] = str(again)[:500]
        finally:
            sampler.stop.set()
            sampler.join()
        return row

    record()
    try:
        for rnd in range(args.warmup + args.rounds):
            for index, n in enumerate(ns):
                offset = (rnd + index) % len(methods)
                for method in methods[offset:] + methods[:offset]:
                    row = run(method, n, rnd)
                    data["runs"].append(row)
                    record()
                    print(method, f"N={n}", f"round={rnd}",
                          {k: row.get(k) for k in ("cold_wall_ms", "steady_wall_ms", "cold_cpu_s", "steady_cpu_s")},
                          "ERROR" if row.get("error") else "ok", flush=True)
    finally:
        if "wt-sccache" in methods:
            sh(work, args.sccache, "--stop-server", env=dict(env, **sccache_env), check=False)
        if (repo / "target").exists():
            shutil.rmtree(repo / "target", ignore_errors=True)
    print(report(data), flush=True)
    failed = any(r.get("error") for r in data["runs"])
    if not failed and not args.keep:
        shutil.rmtree(out / "work")
        shutil.rmtree(vhome, ignore_errors=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
