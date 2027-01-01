#!/usr/bin/env python3
"""Walk one sequence of related Deltas in retained Git directories and vepo workers.

Every method keeps one directory for the whole sequence. Only one method is
allocated at a time. A transition is timed from the request to switch until a
build in that directory passes verification against an independent reference.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import uuid

from git_workflow_bench import Edit, Env, Fixture, FIXTURES, GIT_ID, ensure_fixture, machine, tool_versions
from slot_research import SOURCE, fixture as kernel_fixture, shared_checkout
from slot_snapshot_bench import elapsed, used

CORE = "crates/core/flags/hiargs.rs"
CORE_MSG = "ripgrep requires at least one pattern to execute a search"
PRINTER = "crates/printer/src/standard.rs"
PRINTER_MSG = "binary file matches (found"
GLOB = "crates/globset/src/lib.rs"
GLOB_MSG = "unclosed character class; missing ']'"
KCONFIG, MAKEFILE = "lib/crc/Kconfig", "lib/crc/Makefile"
MARKER = "cyclic redundancy check"

RIPGREP = Fixture(
    name="ripgrep", url="https://github.com/BurntSushi/ripgrep",
    commit="4649aa9700619f94cf9c66876e9549d83420e16c",  # tag 14.1.1
    edit_a=Edit(CORE, CORE_MSG, CORE_MSG + " [a]"), edit_b=Edit(GLOB, GLOB_MSG, GLOB_MSG + " [b]"),
    literal="hiargs", regex="hiargs")

# name -> (parents, edits applied after combining the parents). Two parents mean a composition.
STATES = {
    "ripgrep": {
        "a": (("base",), [(CORE, CORE_MSG, CORE_MSG + " [core-v1]")]),
        "b1": (("a",), [(PRINTER, PRINTER_MSG, "binary file matches [printer] (found")]),
        "b2": (("a",), [(GLOB, GLOB_MSG, "unclosed character class [globset]; missing ']'")]),
        "c": (("b1", "b2"), []),
        "a2": (("a",), [(CORE, "[core-v1]", "[core-v2]")]),
        "d": (("c",), [(CORE, "[core-v1]", "[core-d]")]),
    },
    "kernel": {
        "a": (("base",), [(KCONFIG, MARKER, "CRC sequence")]),
        "b1": (("a",), [(SOURCE, "child tree generated", "sequence banner one")]),
        "b2": (("a",), [(MAKEFILE, MARKER, "CRC sequence")]),
        "c": (("b1", "b2"), []),
        "a2": (("a",), [(KCONFIG, "CRC sequence", "CRC sequence two")]),
        "d": (("c",), [(SOURCE, "sequence banner one", "sequence banner d")]),
    },
}
# Starts and ends at "a". Sibling forks, a composition, a far rewind and the v1 -> v2 -> v1 trap.
SEQUENCE = ["b1", "b2", "c", "a", "a2", "a", "d", "b1", "c", "a"]
METHODS = ("plain", "plain-tuned", "worktree", "worktree-tuned", "reopen", "live", "live-noprewarm")
# Best-tuned Git for a large tree: sparse index, index v4 and no trailing index hash.
TUNED = ("-c", "feature.manyFiles=true", "-c", "index.skipHash=true")
DEP_OLD = 'textwrap = { version = "0.16.0", default-features = false }\n'
DEP_NEW = DEP_OLD + 'cfg-if = "1"\n'
PROBE_FILE = "untracked-probe.txt"


def sh(cwd, *cmd, env=None, check=True):
    p = subprocess.run([str(c) for c in cmd], cwd=cwd, env=env, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))} rc={p.returncode}\n{p.stderr.decode(errors='replace')[-2000:]}")
    return p


def contents(base_text, states):
    """Full text of every edited path in every state. Each anchor must occur exactly once."""
    files = {"base": dict(base_text)}
    for name, (parents, edits) in states.items():
        merged = dict(files[parents[0]])
        for other in parents[1:]:
            for path, text in files[other].items():
                if text != files["base"][path]:
                    if merged[path] not in (files["base"][path], text):
                        raise ValueError(f"{name}: parents overlap in {path}")
                    merged[path] = text
        for path, old, new in edits:
            if merged[path].count(old) != 1:
                raise ValueError(f"{name}: anchor {old!r} must occur once in {path}")
            merged[path] = merged[path].replace(old, new)
        files[name] = merged
    return files


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def summarize(data):
    """Medians over measured (non-warmup) runs. Pure function of results.json."""
    out = {}
    for method in dict.fromkeys(r["method"] for r in data["runs"]):
        runs = [r for r in data["runs"] if r["method"] == method and not r["warmup"] and not r.get("error")]
        if not runs:
            continue
        steps = [s for r in runs for s in r["transitions"]]
        row = dict(runs=len(runs), transitions=len(steps))
        for key in ("alloc_ms", "cold_build_ms", "teardown_ms", "sequence_ms", "total_ms", "idle_rss_mb",
                    "peak_rss_mb", "target_mb", "disk_mb"):
            row[key] = med(r.get(key) for r in runs)
            row[key + "_range"] = [min((r[key] for r in runs if r.get(key) is not None), default=None),
                                   max((r[key] for r in runs if r.get(key) is not None), default=None)]
        for key in ("ready_ms", "build_ms", "probe_ms", "pass_ms", "rewritten"):
            row[key] = med(s[key] for s in steps)
            row[key + "_range"] = [min(s[key] for s in steps), max(s[key] for s in steps)]
        out[method] = row
    return out


def payback(summary, method, against="worktree"):
    """Transitions needed before the extra setup of `method` is repaid, or None if never."""
    a, b = summary.get(method), summary.get(against)
    if not a or not b:
        return None
    extra = (a["alloc_ms"] + a["cold_build_ms"]) - (b["alloc_ms"] + b["cold_build_ms"])
    saving = b["pass_ms"] - a["pass_ms"]
    if extra <= 0:
        return 0
    return None if saving <= 0 else extra / saving


def report(data):
    s = summarize(data)

    def f(v, digits=0):
        return "—" if v is None else f"{v:,.{digits}f}"

    def rng(row, key):
        lo, hi = row[key + "_range"]
        return f"{f(row[key])} ({f(lo)}–{f(hi)})"
    lines = [f"# Delta sequence on {data['fixture']}", "",
             f"vepo {data['revision']} on {data['machine']['platform']}, {data['machine']['cpus']} CPUs. "
             f"{data['rounds']} measured rounds after {data['warmup']} discarded, "
             f"{len(data['sequence'])} transitions each. Times are ms, medians with (min–max).", "",
             "## Per transition", "",
             "| Method | n | Ready | Build | Time to passing output | Files rewritten |", "|---|---:|---:|---:|---:|---:|"]
    for m, r in s.items():
        lines.append(f"| {m} | {r['transitions']} | {rng(r, 'ready_ms')} | {rng(r, 'build_ms')} | "
                     f"{rng(r, 'pass_ms')} | {f(r['rewritten'])} |")
    lines += ["", "## Whole sequence, setup and teardown charged", "",
              "| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m, r in s.items():
        pb = payback(s, m)
        note = "—" if m == "worktree" else "never" if pb is None else f"{pb:.1f} transitions"
        lines.append(f"| {m} | {r['runs']} | {rng(r, 'alloc_ms')} | {rng(r, 'cold_build_ms')} | "
                     f"{rng(r, 'sequence_ms')} | {f(r['teardown_ms'])} | {rng(r, 'total_ms')} | {note} |")
    lines += ["", "## Memory and disk", "", "| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |",
              "|---|---:|---:|---:|---:|"]
    for m, r in s.items():
        lines.append(f"| {m} | {f(r['idle_rss_mb'], 1)} | {f(r['peak_rss_mb'], 1)} | {f(r['target_mb'], 1)} | {f(r['disk_mb'], 1)} |")
    extras = [r for r in data["runs"] if not r["warmup"] and not r.get("error")]
    if any("dirty" in r for r in extras):
        lines += ["", "## Untracked file written before a transition", "",
                  "| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |",
                  "|---|---:|---:|---:|---:|---:|"]
        for m in s:
            rows = [r["dirty"] for r in extras if r["method"] == m and "dirty" in r]
            lines.append(f"| {m} | {len(rows)} | {sum(d['leaked'] for d in rows)} | "
                         f"{sum(bool(d.get('in_delta')) for d in rows)} | {sum(d['passed'] for d in rows)} | "
                         f"{f(med(d.get('clean_ms') for d in rows), 1)} |")
    if any("dependency" in r for r in extras):
        lines += ["", "## Cargo.toml and Cargo.lock change, then back", "",
                  "| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |", "|---|---:|---:|---:|---:|"]
        for m in s:
            rows = [r["dependency"] for r in extras if r["method"] == m and "dependency" in r]
            same = [d["forward"].get("same_pid") for d in rows]
            lines.append(f"| {m} | {len(rows)} | {f(med(d['forward']['pass_ms'] for d in rows))} | "
                         f"{f(med(d['back']['pass_ms'] for d in rows))} | "
                         f"{'—' if same and same[0] is None else sum(bool(x) for x in same)} |")
    if data.get("stale_trap"):
        lines += ["", f"Stale-build trap: {json.dumps(data['stale_trap'])}"]
    lines += [""] + [f"- FAILED {r['method']} round {r['round']}: {r['error']}" for r in data["runs"] if r.get("error")]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vepo", type=Path, required=True)
    p.add_argument("--fixture", choices=tuple(STATES), required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--reuse", type=Path, required=True, help="private input checkouts kept between runs")
    p.add_argument("--cache", type=Path, default=Path.home() / ".cache/vepo-bench/fixtures")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--warmup", type=int, default=1)
    p.add_argument("--transitions", type=int, default=len(SEQUENCE))
    p.add_argument("--methods", default=",".join(METHODS))
    p.add_argument("--settle", type=float, default=15, help="idle seconds after the cold build, sampling lease RSS")
    p.add_argument("--no-extras", action="store_true")
    args = p.parse_args()
    methods = args.methods.split(",")
    if set(methods) - set(METHODS) or not 1 <= args.transitions <= len(SEQUENCE):
        p.error("unknown method or transition count")
    for name in ("git_workflow_bench", "slot_lifecycle_bench", "slot_transition_bench", "slot_snapshot_bench"):
        if subprocess.run(["pgrep", "-f", name], stdout=subprocess.DEVNULL).returncode == 0:
            raise RuntimeError(f"{name} is running")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    kernel = args.fixture == "kernel"
    states = dict(STATES[args.fixture])
    sequence = SEQUENCE[:args.transitions]
    fx = FIXTURES["linux"] if kernel else RIPGREP
    e = Env(fx, ensure_fixture(fx, args.cache.resolve()), out / "work", args.vepo.resolve())
    env = dict(e.env, VEPO_LAZY_SLOT="0", VEPO_SLOT_TRACE="1", CARGO_TERM_COLOR="never")
    env.pop("VEPO_SLOT_PREWARM", None)
    env.pop("CARGO_TARGET_DIR", None)
    work = e.work

    # The vepo host repository. Its HEAD never moves.
    if kernel:
        repo, info, _, _ = kernel_fixture(e, args.reuse.resolve(), "full")
        base = info["target"]
    else:
        repo = args.reuse.resolve() / f"ripgrep-{fx.commit}" / "ripgrep"
        base = fx.commit
        if not repo.exists():
            repo.parent.mkdir(parents=True)
            shared_checkout(e.pristine, repo, env)
            e.git(repo, "checkout", "-qf", "--detach", base)
            e.v(repo, "init")
        if e.git(repo, "rev-parse", "HEAD").stdout.strip() != base or e.git(repo, "status", "--porcelain").stdout.strip():
            raise RuntimeError("changed ripgrep input checkout")

    def git(cwd, *cmd, extra=None, check=True):
        return sh(cwd, "git", *GIT_ID, *cmd, env=dict(env, **(extra or {})), check=check).stdout.decode()

    # Git side: an unchecked-out repository holding one commit per state.
    gitside = work / "gitside"
    shared_checkout(repo, gitside, env)
    paths = sorted({path for _, edits in states.values() for path, _, _ in edits})
    base_text = {path: git(gitside, "show", f"{base}:{path}") for path in paths}
    commits = {"base": base}

    def commit_state(name, texts):
        with tempfile.TemporaryDirectory() as tmp:
            index = dict(GIT_INDEX_FILE=str(Path(tmp) / "index"))
            git(gitside, "read-tree", base, extra=index)
            for path, text in texts.items():
                blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=gitside, env=env, input=text.encode(),
                                      check=True, stdout=subprocess.PIPE).stdout.decode().strip()
                mode = git(gitside, "ls-tree", base, path).split()[0]
                git(gitside, "update-index", "--cacheinfo", f"{mode},{blob},{path}", extra=index)
            tree = git(gitside, "write-tree", extra=index).strip()
        commits[name] = git(gitside, "commit-tree", tree, "-p", base, "-m", f"state {name}").strip()

    files = contents(base_text, states)
    for name in states:
        commit_state(name, files[name])

    tracked = git(gitside, "ls-tree", "-r", "--name-only", base, *(["lib"] if kernel else [])).splitlines()
    probe_dir = work / "probe"
    probe_dir.mkdir()
    (probe_dir / "text.txt").write_text("needle\n")
    (probe_dir / "bin.dat").write_bytes(b"needle\0x\n")

    def add_worktree(root, state, tuned=()):
        git(gitside, *tuned, "worktree", "add", "-q", "--detach", "--no-checkout", root, commits[state])
        if kernel:
            git(root, *tuned, "sparse-checkout", "set", "--cone", *(["--sparse-index"] if tuned else []), "lib")
        git(root, *tuned, "checkout", "-q")

    def build(root, tag):
        if kernel:
            binary = work / f"gen-{tag}"
            sh(root, "cc", "-O2", SOURCE, "-o", binary, env=env)
        else:
            sh(root, "cargo", "build", "--locked", "--offline", "-q", env=env)

    def probe(root, tag):
        if kernel:
            # Kconfig and Makefile edits do not reach the generator, so the probe also
            # reads every edited file from the directory.
            return sh(root, work / f"gen-{tag}", env=env).stdout + b"".join(
                hashlib.sha256((root / path).read_bytes()).digest() for path in paths)
        rg = root / "target/debug/rg"
        result = b""
        for cmd in ([rg], [rg, "-g", "[", "needle", "text.txt"], [rg, "needle", "bin.dat"]):
            q = sh(probe_dir, *cmd, env=env, check=False)
            result += q.stdout + q.stderr
        return result

    def verify_files(root, state):
        for path, text in files[state].items():
            if (root / path).read_text() != text:
                raise RuntimeError(f"wrong {path} for state {state}")

    def snapshot(root):
        result = {}
        for path in tracked:
            try:
                st = os.lstat(root / path)
                result[path] = (st.st_ino, st.st_mtime_ns, st.st_size)
            except FileNotFoundError:
                result[path] = None
        return result

    # Independent reference: its own worktree, every state built after a real Git checkout.
    setup = time.perf_counter()
    reference = work / "reference"
    add_worktree(reference, "a")
    if not kernel:
        sh(reference, "cargo", "fetch", "--locked", "-q", env=env)
    expected, stale_trap = {}, None
    order = list(states)

    def reference_state(name):
        git(reference, "checkout", "-qf", "--detach", commits[name])
        verify_files(reference, name)
        build(reference, "reference")
        return probe(reference, "reference")

    for name in order:
        expected[name] = reference_state(name)
    if len(set(expected.values())) != len(expected):
        raise RuntimeError("states are not distinguishable by output")
    if not kernel:
        # Prove the probe catches a stale binary. Restore v1 text under v2's build
        # with a timestamp older than that build, the way a careless sync could.
        reference_state("a")
        old = os.stat(reference / CORE).st_mtime_ns
        kept = reference_state("a2")
        (reference / CORE).write_text(files["a"][CORE])
        os.utime(reference / CORE, ns=(old, old))
        build(reference, "reference")
        fooled = probe(reference, "reference")
        # Two separate facts: whether this cargo is fooled by the old timestamp, and
        # whether a binary left over from v2 would fail the check for v1.
        stale_trap = dict(cargo_kept_stale_binary_after_backdated_restore=fooled == expected["a2"],
                          leftover_v2_binary_fails_v1_check=kept != expected["a"])
        if not args.no_extras:
            # A valid lockfile for one added dependency that is already in the registry cache.
            git(reference, "checkout", "-qf", "--detach", commits["a"])
            toml = (reference / "Cargo.toml").read_text()
            if toml.count(DEP_OLD) != 1:
                raise RuntimeError("Cargo.toml anchor changed")
            base_lock = (reference / "Cargo.lock").read_text()
            (reference / "Cargo.toml").write_text(toml.replace(DEP_OLD, DEP_NEW))
            sh(reference, "cargo", "metadata", "--offline", "--format-version", "1", env=env)
            lock = (reference / "Cargo.lock").read_text()
            if lock == base_lock:
                raise RuntimeError("lockfile did not change")
            for name in files:
                files[name].update({"Cargo.toml": toml, "Cargo.lock": base_lock})
            files["l"] = dict(files["a"], **{"Cargo.toml": toml.replace(DEP_OLD, DEP_NEW), "Cargo.lock": lock})
            commit_state("l", files["l"])
            expected["l"] = reference_state("l")

    # vepo side: the same states as Deltas on the same base.
    prefix = "seq-" + uuid.uuid4().hex[:8] + "-"
    refs = {name: prefix + name for name in list(states) + (["l"] if "l" in files else [])}

    def v(*cmd, venv=None, check=True):
        return sh(repo, e.vepo, *cmd, env=venv or env, check=check).stdout.decode().strip()

    for name, (parents, edits) in states.items():
        if len(parents) == 2:
            v("compose", refs[parents[0]], refs[parents[1]], "--as", refs[name], "--fail-on-conflict")
        elif parents[0] == "base":
            v("new", refs[name])
        else:
            v("fork", refs[parents[0]], refs[name])
        for path, old, new in edits:
            v("edit", refs[name], path, "--replace", old, "--with", new)
    if "l" in files:
        v("fork", refs["a"], refs["l"])
        v("edit", refs["l"], "Cargo.toml", "--replace", DEP_OLD, "--with", DEP_NEW)
        lockfile = work / "Cargo.lock.l"
        lockfile.write_text(files["l"]["Cargo.lock"])
        v("edit", refs["l"], "Cargo.lock", "--file", lockfile)

    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=Path(__file__).parent, capture_output=True,
                              text=True).stdout.strip()
    data = dict(fixture=args.fixture, machine=machine(), tools=tool_versions(e.vepo), revision=revision,
                vepo_sha256=hashlib.sha256(args.vepo.read_bytes()).hexdigest(),
                harness_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                base=base, commits=commits, sequence=sequence, rounds=args.rounds, warmup=args.warmup,
                methods=methods, settle_s=args.settle, target_dir="per directory, never shared",
                expected={k: hashlib.sha256(x).hexdigest() for k, x in expected.items()},
                stale_trap=stale_trap, reference_setup_ms=elapsed(setup), runs=[])

    def record():
        tmp = out / "results.json.tmp"
        tmp.write_text(json.dumps(data, indent=2) + "\n")
        tmp.replace(out / "results.json")
        (out / "results.md").write_text(report(data))

    class GitDir:
        vepo = False

        def __init__(self, name, tag):
            self.name, self.root = name, work / f"dir-{tag}"
            self.worktree = name.startswith("worktree")
            self.tuned = TUNED if name.endswith("-tuned") else ()

        def alloc(self):
            if self.worktree:
                add_worktree(self.root, "a", self.tuned)
            else:
                shared_checkout(gitside, self.root, env)
                git(self.root, *self.tuned, "checkout", "-qf", "--detach", commits["a"])

        def goto(self, state):
            git(self.root, *self.tuned, "checkout", "-q", "--detach", commits[state])

        def free(self):
            if self.worktree:
                git(gitside, "worktree", "remove", "--force", self.root)
            else:
                shutil.rmtree(self.root)

        def pid(self):
            return None

    class Worker:
        vepo = True

        def __init__(self, name, tag):
            self.name, self.live, self.ref = name, name.startswith("live"), prefix + "worker-" + tag
            home = work / f"pool-{tag}"
            self.home = home
            self.env = dict(env, VEPO_SKELETON_DIR=str(home / "skeletons"), VEPO_CACHE_DIR=str(home / "cache"),
                            VEPO_INDEX_DIR=str(home / "index"), VEPO_DEP_CACHE_DIR=str(home / "deps"))
            if name == "live-noprewarm":
                self.env["VEPO_SLOT_PREWARM"] = "0"
            self.root, self.open = None, False

        def alloc(self):
            v("fork", refs["a"], self.ref, "--force", venv=self.env)
            self.root = Path(v("slot", "create", self.ref, venv=self.env))
            self.open = True

        def goto(self, state):
            if self.live:
                # Checkpoint local writes before retargeting. Without this a pending
                # untracked file makes the next sync leave the directory on the old
                # Delta while the ref moves (reproduced at 7a63a7d, see repro_dirty.sh).
                v("slot", "sync", self.ref, venv=self.env)
                v("fork", refs[state], self.ref, "--force", venv=self.env)
                v("slot", "sync", self.ref, venv=self.env)
                return
            v("slot", "remove", self.ref, venv=self.env)
            self.open = False
            v("fork", refs[state], self.ref, "--force", venv=self.env)
            path = Path(v("slot", "create", self.ref, venv=self.env))
            self.open = True
            if path != self.root:
                raise RuntimeError("reopen used a different directory")

        def free(self):
            if self.open:
                v("slot", "remove", self.ref, venv=self.env, check=False)
            v("drop", self.ref, venv=self.env, check=False)
            shutil.rmtree(self.home, ignore_errors=True)

        def pid(self):
            for path in (repo / ".vepo/leases").glob("*.json"):
                try:
                    meta = json.loads(path.read_text())
                except (OSError, ValueError):
                    continue
                if meta.get("delta") == self.ref:
                    return meta["pid"]
            return None

    def rss_mb(pid):
        try:
            for line in Path(f"/proc/{pid}/status").read_text().splitlines():
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024 / 1e6
        except (OSError, TypeError):
            pass
        return None

    def step(m, state, tag):
        before = snapshot(m.root)
        pid = m.pid()
        row = dict(state=state)
        start = time.perf_counter()
        m.goto(state)
        row["ready_ms"] = elapsed(start)
        after = snapshot(m.root)
        row["rewritten"] = sum(before[k] != after[k] for k in before)
        verify_files(m.root, state)
        start = time.perf_counter()
        build(m.root, tag)
        row["build_ms"] = elapsed(start)
        start = time.perf_counter()
        output = probe(m.root, tag)
        row["probe_ms"] = elapsed(start)
        if output != expected[state]:
            raise RuntimeError(f"stale or wrong output at state {state}")
        row["pass_ms"] = round(row["ready_ms"] + row["build_ms"] + row["probe_ms"], 3)
        if m.vepo:
            row["same_pid"] = m.pid() == pid
            row["lease_rss_mb"] = rss_mb(m.pid())
        return row

    def run(method, rnd):
        tag = f"{method}-{rnd}"
        m = (Worker if method in ("reopen", "live", "live-noprewarm") else GitDir)(method, tag)
        row = dict(method=method, round=rnd, warmup=rnd < args.warmup, transitions=[])
        peak, stop = [0.0], threading.Event()

        def sample():
            while not stop.wait(0.25):
                value = rss_mb(m.pid()) if m.vepo else None
                if value:
                    peak[0] = max(peak[0], value)
        sampler = threading.Thread(target=sample, daemon=True)
        sampler.start()
        disk = used(out)
        try:
            start = time.perf_counter()
            m.alloc()
            row["alloc_ms"] = elapsed(start)
            verify_files(m.root, "a")
            start = time.perf_counter()
            build(m.root, tag)
            row["cold_build_ms"] = elapsed(start)
            if probe(m.root, tag) != expected["a"]:
                raise RuntimeError("wrong output after first build")
            if m.vepo:
                time.sleep(args.settle)
                row["idle_rss_mb"] = rss_mb(m.pid())
            for state in sequence:
                row["transitions"].append(step(m, state, tag))
            row["sequence_ms"] = round(sum(s["pass_ms"] for s in row["transitions"]), 3)
            at_start = sequence[-1] == "a"
            if not args.no_extras and at_start:
                (m.root / PROBE_FILE).write_text("left behind\n")
                time.sleep(1)
                dirty = step(m, "b1", tag)
                dirty = dict(leaked=(m.root / PROBE_FILE).exists(), passed=True, pass_ms=dirty["pass_ms"])
                if m.vepo:
                    dirty["in_delta"] = sh(repo, e.vepo, "read", m.ref, PROBE_FILE, env=m.env, check=False).returncode == 0
                    (m.root / PROBE_FILE).unlink(missing_ok=True)
                else:
                    start = time.perf_counter()
                    git(m.root, "clean", "-fdq")
                    dirty["clean_ms"] = elapsed(start)
                    dirty["after_clean"] = (m.root / PROBE_FILE).exists()
                row["dirty"] = dirty
                step(m, "a", tag)
                if "l" in files:
                    row["dependency"] = dict(forward=step(m, "l", tag), back=step(m, "a", tag))
            target = m.root / "target"
            if target.is_dir():
                row["target_mb"] = int(sh(work, "du", "-sb", target).stdout.split()[0]) / 1e6
            row["disk_mb"] = (used(out) - disk) / 1e6
            start = time.perf_counter()
            m.free()
            row["teardown_ms"] = elapsed(start)
            row["total_ms"] = round(row["alloc_ms"] + row["cold_build_ms"] + row["sequence_ms"] + row["teardown_ms"], 3)
        except Exception as error:  # noqa: BLE001
            row["error"] = str(error)[:1500]
            print("FAILED", tag, row["error"], flush=True)
            try:
                m.free()
            except Exception as again:  # noqa: BLE001
                row["cleanup_error"] = str(again)[:500]
        finally:
            stop.set()
            sampler.join()
        if m.vepo:
            row["peak_rss_mb"] = peak[0] or None
        return row

    record()
    try:
        for rnd in range(args.warmup + args.rounds):
            offset = rnd % len(methods)
            for method in methods[offset:] + methods[:offset]:
                row = run(method, rnd)
                data["runs"].append(row)
                record()
                print(method, rnd, {k: row.get(k) for k in ("alloc_ms", "cold_build_ms", "sequence_ms", "total_ms")},
                      flush=True)
    finally:
        v("drop", *refs.values(), check=False)
    print(report(data), flush=True)
    failed = any(r.get("error") for r in data["runs"])
    if not failed:
        shutil.rmtree(out / "work")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
