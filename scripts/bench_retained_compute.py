#!/usr/bin/env python3
"""Compare active and retained alternatives against packed Git storage.

Read two tracked dashboard files at the source HEAD. Run trusted, selected-input
checks on disposable Vepo repositories, with no build or publication. Packed Git
represents candidate storage only. Output is a single JSON object.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path

if __name__ == "__main__":
    # Also support launching with python -I, which omits the script directory.
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import bench_guard

PY = "scripts/render_scaling.py"
HTML = "scripts/scaling.html"
OLD = "(1, 2, 4, 8, 16)"
IDENT = "bench <bench@example.invalid> 1700000000 +0000"
LIMIT = 96 * 1024 * 1024

COMMON = """import pathlib, hashlib, json
raw = pathlib.Path('scripts/scaling.html').read_bytes()
if raw.count(b'/*DATA*/') != 1: raise ValueError('template')
print(json.dumps([hashlib.sha256(raw).hexdigest(), 'template']))
"""
CHANGED = """import ast, pathlib, hashlib, json
raw = pathlib.Path('scripts/render_scaling.py').read_bytes()
compile(raw, 'scripts/render_scaling.py', 'exec')
probes, = [ast.literal_eval(n.iter) for n in ast.walk(ast.parse(raw)) if isinstance(n, ast.comprehension)]
if tuple(sorted(set(probes))) != probes: raise ValueError('probe order')
print(json.dumps([hashlib.sha256(raw).hexdigest(), probes[-1]]))
"""


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(obj):
    return sha(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def valid(s):
    return isinstance(s, str) and re.fullmatch("[0-9a-f]{64}", s) is not None


def run(repo, env, *args, data=b""):
    return subprocess.run(args, cwd=repo, env=env, input=data, stdout=subprocess.PIPE, check=True).stdout


def sizes(path):
    """Count regular-file allocations. Keep SQLite sidecars visible even when empty."""
    totals = Counter()
    for file in path.rglob("*"):
        if file.is_symlink() or not file.is_file():
            continue
        relative = file.relative_to(path)
        name = relative.parts[0]
        if len(relative.parts) > 1 and file.name.endswith((".db", "-shm", "-wal")):
            name = str(relative)
        totals[name] += file.stat().st_blocks * 512
    return dict(bytes=sum(totals.values()), by_path=dict(totals))


def budget(root):
    require(sizes(root)["bytes"] < LIMIT, "temporary allocation limit reached")


def snapshot(repo, db):
    store = repo / ".vepo"
    live = sizes(store)
    checkpoint = db.execute("pragma wal_checkpoint(truncate)").fetchone()
    require(checkpoint == (0, 0, 0), checkpoint)
    drained = sizes(store)
    return dict(live=live, checkpointed=drained, checkpoint=checkpoint)


def ledger(db, seed, pins, group):
    expected = {"seed": seed, **({} if group else pins)}
    require(dict(db.execute("select name,delta_id from refs")) == expected, "ref mismatch")
    require({r[0] for r in db.execute("select id from deltas")} == set(expected.values()), "child rows")
    parents = set(db.execute("select delta_id,parent_id,ord from delta_parents"))
    require(parents == (set() if group else {(v, seed, 0) for v in pins.values()}), "parent rows")
    log = db.execute("select action,ref_name,new_delta_id from op_log order by id").fetchall()
    require(log == [("create", k, v) for k, v in expected.items()], "history mismatch")
    if group:
        require(db.execute("select group_id,parent_id from variant_groups").fetchall()
                == [(group, seed)], "group mismatch")
    require(db.execute("pragma integrity_check").fetchall() == [("ok",)], "integrity")
    require(not db.execute("pragma foreign_key_check").fetchall(), "foreign keys")
    return dict(refs=len(expected), deltas=len(expected), parents=len(parents), operations=len(log))


def plan():
    def step(name, path, code):
        return dict(name=name, command=[sys.executable, "-I", "-B", "-S", "-c", code],
                    inputs={"PathPrefixes": [path]}, cacheable=True, deps=[], outputs=[],
                    toolchain={"binaries": [sys.executable]})
    return {"steps": [step("common", HTML, COMMON), step("changed", PY, CHANGED)]}


def validate(data, pins, html, contents):
    """Verify per-choice observations before crediting any batch reuse."""
    require(len(contents) == len(pins) and set(data["reports"]) == set(pins), "label coverage")
    require(len(set(pins.values())) == len(pins) and all(map(valid, pins.values())), "child IDs")
    counters, keys = Counter(), {}
    for i, (name, oid) in enumerate(pins.items()):
        rows = data["reports"][name]
        require(len(rows) == 2 and {r.get("step_name") for r in rows} == {"changed", "common"}, name)
        for row in rows:
            step = row["step_name"]
            require(row.get("delta_id") == oid and type(row.get("exit_code")) is int
                    and row["exit_code"] == 0 and row.get("stderr") == "", row)
            expected = [sha(html), "template"] if step == "common" else [sha(contents[i]), i + 17]
            require(json.loads(row["stdout"]) == expected, (name, row))
            require(row.get("status") in {"Executed", "BatchHit", "InflightCoalesced"}, row)
            counters[step, row["status"]] += 1
            signature = tuple(row.get(k) for k in ("recipe_digest", "input_digest", "compute_key"))
            require(all(valid(s) for s in signature), signature)
            keys[name, step] = signature
    n = len(pins)
    # The common check must reuse one computation. Only the recipe is
    # constant across changed projections, each of which must execute.
    for idx in range(3):
        common = {keys[name, "common"][idx] for name in pins}
        changed = {keys[name, "changed"][idx] for name in pins}
        require(len(common) == 1, "common key")
        require(len(changed) == (1 if idx == 0 else n), "changed key")
        require(common.isdisjoint(changed), "unexpected overlap between distinct steps")
    require(counters["common", "Executed"] == 1 and counters["changed", "Executed"] == n, counters)
    counts = dict(executed_count=n + 1, cache_hit_count=counters["common", "BatchHit"],
                  coalesced_count=counters["common", "InflightCoalesced"],
                  failed_count=0, early_cutoff_count=0)
    for key, expected in counts.items():
        require(type(data.get(key)) is int and data[key] == expected, f"incorrect {key}")
    return dict(keys_sha256=digest(sorted(keys.items())), counts=counts)


def vepo_arm(repo, env, binary, seed, requests, contents, html, group_mode, jobs):
    def cmd(*args, data=b""):
        return json.loads(run(repo, env, binary, *args, "--json", data=data))

    path = repo.parent / "plan.json"
    path.write_text(json.dumps(plan()))
    store = repo / ".vepo"
    with closing(sqlite3.connect(store / "vepo.db", isolation_level=None)) as db:
        # Keep a reader connection open but outside a transaction so WAL/SHM
        # survive CLI process exit until the explicit checkpoint.
        db.execute("select count(*) from refs").fetchone()
        initial = snapshot(repo, db)
        result = cmd("fork", "seed", "--expected-delta-id", seed, "--variants", "-",
                     *(["--retain-group"] if group_mode else []), data=json.dumps(requests).encode())
        require(result["from"] == "seed" and result["delta_id"] == seed, result)
        group = result.get("group")
        if group_mode:
            require(valid(group) and result["count"] == len(requests), result)
            result = cmd("variant-group", "show", group)
            require(result["group"] == group and result["delta_id"] == seed, "group receipt")
        else:
            require(group is None, "unexpected group")
        rows = result["variants"]
        require([r["name"] for r in rows] == [r["name"] for r in requests], "order mismatch")
        pins = {r["name"]: r["delta_id"] for r in rows}
        require(all(map(valid, pins.values())) and len(set(pins.values()) | {seed}) == len(rows) + 1,
                "missing or duplicate child ID")
        created = snapshot(repo, db)
        budget(repo.parent.parent)
        before = ledger(db, seed, pins, group)
        data = cmd("compute", "batch", *(["--variant-group", group] if group else []), *pins,
                   "--selected-inputs", "--batch-only-all",
                   "--plan", path, "--jobs", str(jobs))
        checked = snapshot(repo, db)
        metrics = validate(data, pins, html, contents)
        if group:
            require(cmd("variant-group", "show", group) == result, "retained choices changed")
        require(before == ledger(db, seed, pins, group), "ledger changed")
    closed = sizes(store)
    # Query only after the final sample. Opening the compute store can create files.
    stats = cmd("compute", "stats")
    persistent = {key: stats[key] for key in ("action_count", "artifact_count", "artifact_bytes")}
    require(all(type(n) is int and n == 0 for n in persistent.values()), "persistent cache populated")
    budget(repo.parent.parent)
    return dict(group=group, seed=seed, persistent=persistent,
                child_ids_sha256=digest(pins), ledger=before,
                initial=initial, created=created, checked=checked, closed=closed,
                creation_bytes=created["checkpointed"]["bytes"] - initial["checkpointed"]["bytes"],
                checked_bytes=checked["checkpointed"]["bytes"] - initial["checkpointed"]["bytes"],
                **metrics)


def packed_git(repo, env, base, requests, contents, html):
    def git(*args, data=b""):
        return run(repo, env, "git", *args, data=data)

    def pack():
        git("repack", "-n", "-a", "-d", "-f", "--no-write-bitmap-index")
        git("pack-refs", "--all")
        return sizes(repo / ".git")

    initial = pack()
    names = ["refs/heads/" + r["name"] for r in requests]
    stream = bytearray()
    for ref, content in zip(names, contents):
        stream.extend(f"commit {ref}\ncommitter {IDENT}\ndata 0\n\nfrom {base}\n".encode())
        stream.extend(f"M 100644 inline {PY}\ndata {len(content)}\n".encode())
        stream.extend(content + b"\n\n")
    git("fast-import", "--quiet", "--done", data=stream + b"done\n")
    packed = pack()
    require(not (repo / ".git/logs").exists(), "unexpected reflogs")
    # Check every packed ref, its parent and both files in the referenced tree.
    refs = git("for-each-ref", "--format=%(refname) %(objectname) %(parent)", "refs/heads/choice-*")
    commits = {}
    for line in refs.decode().splitlines():
        ref, commit, parent = line.split()
        require(parent == base, "wrong parent")
        commits[ref] = commit
    require(set(commits) == set(names) and len(set(commits.values())) == len(names), "lost Git ref")
    query = "".join(f"{commits[n]}:{p}\n" for n in names for p in (PY, HTML))
    blobs = git("cat-file", "--batch-check=%(objectname)", data=query.encode()).decode().splitlines()

    def blob(content):
        return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()

    require(blobs == [blob(file) for content in contents for file in (content, html)], "Git tree mismatch")
    git("fsck", "--strict", "--no-progress")
    budget(repo.parent.parent)
    return dict(initial=initial, packed=packed, creation_bytes=packed["bytes"] - initial["bytes"],
                commits_sha256=digest(commits), verified=len(commits), reflogs=False)


def clean_env(home):
    return dict(HOME=str(home), TMPDIR=str(home), PATH=os.environ["PATH"], GIT_NO_REPLACE_OBJECTS="1",
                VEPO_DATA_DIR=str(home / "data"), VEPO_SKELETON_DIR=str(home / "slots"),
                VEPO_INDEX_DIR=str(home / "indexes"), VEPO_EVENTS="off", VEPO_NO_SHIM="1",
                GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, LC_ALL="C",
                GIT_AUTHOR_NAME="bench", GIT_AUTHOR_EMAIL="bench@example.invalid",
                GIT_COMMITTER_NAME="bench", GIT_COMMITTER_EMAIL="bench@example.invalid",
                GIT_AUTHOR_DATE="1700000000 +0000", GIT_COMMITTER_DATE="1700000000 +0000")


def create_fixture(repo, env, src, html):
    """Prepare the same two-file seed for all three arms."""
    (repo / "scripts").mkdir(parents=True)
    (repo / PY).write_bytes(src)
    (repo / HTML).write_bytes(html)

    def git(*args):
        return run(repo, env, "git", *args).decode().strip()

    git("init", "--object-format=sha1", "-qb", "seed")
    for key, value in [("core.logAllRefUpdates", "false"), ("gc.auto", "0"),
                       ("pack.threads", "1"), ("repack.writeBitmaps", "false")]:
        git("config", key, value)
    git("add", "scripts")
    git("commit", "-qm", "seed")
    return git("rev-parse", "HEAD")


def run_bench(binary: Path, source: Path, count: int, jobs: int) -> dict:
    require(2 <= count <= 1024 and 1 <= jobs <= 8, "count 2..1024, jobs 1..8")
    require(binary.is_absolute(), "--vepo must be an absolute path")
    binary = binary.resolve(strict=True)
    source = source.resolve(strict=True)
    with tempfile.TemporaryDirectory(suffix=".noindex") as td:
        root = Path(td).resolve()
        home = root / "home"
        home.mkdir()
        env = clean_env(home)
        # git -C resolves both bare repositories and working trees. Pin HEAD
        # once, ignoring any local modifications and later branch moves.
        rev = run(root, env, "git", "-C", source, "rev-parse", "--verify", "HEAD^{commit}").decode().strip()
        src, html = [run(root, env, "git", "-C", source, "show", f"{rev}:{p}") for p in (PY, HTML)]
        require(src.count(OLD.encode()) == 1 and html.count(b"/*DATA*/") == 1, "unexpected source")
        binary_sha = sha(binary.read_bytes())
        requests = [
            dict(name=f"choice-{i:04d}", edits=[{"path": PY, "replace": OLD,
                                               "with": f"(1, 2, 4, 8, {17 + i})"}])
            for i in range(count)
        ]
        contents = [src.replace(OLD.encode(), r["edits"][0]["with"].encode()) for r in requests]
        seed_repo = root / "fixture"
        base = create_fixture(seed_repo, env, src, html)
        result = dict(source=rev, fixture=base, count=count, jobs=jobs,
                      git=run(root, env, "git", "--version").decode().strip(),
                      version=run(root, env, binary, "--version").decode().strip(),
                      binary_sha256=binary_sha, plan_sha256=digest(plan()),
                      choice_bytes_sha256=digest(list(map(sha, contents))),
                      metric="sum of regular-file st_blocks * 512; no directory blocks or extent audit")
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            repo = Path(scratch) / "repo"
            shutil.copytree(seed_repo, repo)
            result["git_storage_only"] = packed_git(repo, env, base, requests, contents, html)

        run(seed_repo, env, binary, "init")
        receipt = json.loads(run(seed_repo, env, binary, "new", "seed", "--base", base, "--json"))
        seed = receipt["delta_id"]
        require(valid(seed) and receipt["name"] == "seed" and receipt["base_oid"] == base, "invalid seed")
        for arm in ("normal", "retained"):
            with tempfile.TemporaryDirectory(dir=root) as scratch:
                repo = Path(scratch) / "repo"
                shutil.copytree(seed_repo, repo)
                result[arm] = vepo_arm(repo, clean_env(Path(scratch)), binary, seed, requests,
                                       contents, html, arm == "retained", jobs)
        normal, retained = result["normal"], result["retained"]
        require(normal["keys_sha256"] == retained["keys_sha256"], "unequal compute")
        # Independently authored revisions can differ in provenance. Compare
        # each report with its own receipt and the verified inputs across arms.
        result["same_child_ids"] = normal["child_ids_sha256"] == retained["child_ids_sha256"]
        require(sha(binary.read_bytes()) == binary_sha, "binary changed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True, help="Absolute path to the Vepo binary")
    parser.add_argument("--source", type=Path, default=Path.cwd(), help="Git checkout or bare repo (default cwd)")
    parser.add_argument("--count", type=int, default=1024, help="Number of choices (2 to 1024)")
    parser.add_argument("--jobs", type=int, default=4, help="Compute workers (1 to 8)")
    args = parser.parse_args()
    if not args.vepo.is_absolute() or not args.vepo.is_file():
        parser.error("--vepo requires an absolute path to a file")
    if not 2 <= args.count <= 1024 or not 1 <= args.jobs <= 8:
        parser.error("--count must be 2..1024 and --jobs must be 1..8")

    def measure():
        result = run_bench(args.vepo, args.source, args.count, args.jobs)
        result["load"] = bench_guard.record()
        print(json.dumps(result, sort_keys=True))
        return 0

    return bench_guard.main("bench_retained_compute", measure, own_load=args.jobs)


if __name__ == "__main__":
    raise SystemExit(main())
