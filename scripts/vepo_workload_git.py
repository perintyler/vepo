"""Aggregate-first Git controls for the pinned Vepo maintenance workload.

Only the paired harness supplies the check argv, isolated environment and final
scorer. Both controls assume a clean standalone fixture, disjoint tracked edits
and a read-only check. Candidate commits stay reachable until scoring finishes.
"""

import hashlib
import re
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

from agent_workload_bench import cpu_seconds, run


def clock():
    return time.perf_counter(), cpu_seconds()


def elapsed(a, z):
    return [round((end - start) * 1000, 2) for start, end in zip(a, z)]


def author(repo, env, base, tasks):
    paths = [t["file"] for t in tasks]
    if len(set(paths)) != len(paths) or any(
            not re.fullmatch(r"[A-Za-z0-9_./-]+", p) or str(Path(p)) != p
            or Path(p).is_absolute() or ".." in Path(p).parts for p in paths):
        raise ValueError("expected disjoint repository-relative fixture paths")
    listing = run(["git", "--literal-pathspecs", "ls-tree", "-rz", base, "--", *paths],
                  repo, env).stdout
    tracked = {}
    for row in listing.split("\0"):
        if row:
            metadata, name = row.split("\t", 1)
            mode, kind, oid = metadata.split()
            if kind != "blob" or mode not in ("100644", "100755"):
                raise ValueError(f"not a regular tracked file: {name}")
            tracked[name] = mode, oid
    if set(tracked) != set(paths):
        raise ValueError("candidate paths do not match base tree")

    # One import creates sibling commits, each changing exactly one file. Use
    # numeric refs and length-prefixed payloads so no task text is Git syntax.
    prefix = "refs/bench-candidates/"
    stream = bytearray()
    edits = {}
    names = {}
    for i, task in enumerate(tasks):
        path = task["file"]
        mode, oid = tracked[path]
        file = repo / path
        if file.is_symlink() or not file.resolve().is_relative_to(repo.resolve()):
            raise ValueError(path)
        source = file.read_bytes()
        raw = b"blob %d\0" % len(source) + source
        if hashlib.new("sha1" if len(base) == 40 else "sha256", raw).hexdigest() != oid:
            raise ValueError(f"checkout differs from base: {path}")
        old, new = task["old"].encode(), task["new"].encode()
        if task.get("kind", "replace") != "replace" or not old or old == new or source.count(old) != 1:
            raise ValueError(f"expected one literal replacement in {path}")
        content = source.replace(old, new, 1)
        edits[file] = content
        ref = prefix + str(i)
        names[task["id"]] = ref
        msg = task["id"].encode()
        stream.extend(f"commit {ref}\ncommitter bench <bench@example.com> now\ndata {len(msg)}\n".encode())
        stream.extend(msg + b"\n")
        stream.extend(f"from {base}\nM {mode} inline {path}\ndata {len(content)}\n".encode())
        stream.extend(content + b"\n\n")
    stream.extend(b"done\n")
    subprocess.run(["git", "fast-import", "--quiet", "--date-format=now", "--done"],
                   cwd=repo, env=env, input=stream, check=True)
    listing = run(["git", "for-each-ref", "--format=%(refname) %(objectname) %(parent)", prefix],
                  repo, env).stdout
    refs = {}
    for row in listing.splitlines():
        ref, oid, parent = row.split()
        if parent != base:
            raise ValueError("unexpected candidate parent")
        refs[ref] = oid
    if set(refs) != set(names.values()) or len(set(refs.values())) != len(tasks):
        raise ValueError("missing or duplicate candidate pins")
    for file, content in edits.items():
        file.write_bytes(content)
    return {name: refs[ref] for name, ref in names.items()}, edits


def solo_passed(repo, env, task, check, expected_exit):
    result = run(check, repo, env, check=False)
    expected = expected_exit if task.get("should_fail") else 0
    if result.returncode != expected:
        raise RuntimeError(f"{task['id']}: expected {expected}, got {result.returncode}: "
                           f"{result.stdout[-500:]} {result.stderr[-500:]}")
    return result.returncode == 0


def single_checks(repo, env, base, tasks, edits, check, expected_exit):
    """Serialize the probes in the aggregate checkout using the exact imported bytes."""
    paths = [t["file"] for t in tasks]
    run(["git", "--literal-pathspecs", "restore", "--source", base, "--", *paths], repo, env)
    passed = []
    for task in tasks:
        path = repo / task["file"]
        original = path.read_bytes()
        path.write_bytes(edits[path])
        passed.append(solo_passed(repo, env, task, check, expected_exit))
        path.write_bytes(original)
    for path, content in edits.items():
        path.write_bytes(content)
    return passed


def pooled_checks(root, repo, env, tasks, pins, slots, check, expected_exit):
    """Lease a detached checkout per worker and reuse it for later pinned commits."""
    available = Queue()
    for i in range(min(slots, len(tasks))):
        available.put((root / f"wt-{i}", False))

    def solo(task):
        wt, ready = available.get()
        try:
            oid = pins[task["id"]]
            if ready:
                run(["git", "checkout", "-q", "-f", "--detach", oid], wt, env)
            else:
                run(["git", "worktree", "add", "-q", "--detach", str(wt), oid], repo, env)
                ready = True
            return solo_passed(wt, env, task, check, expected_exit)
        finally:
            available.put((wt, ready))

    with ThreadPoolExecutor(max_workers=min(slots, len(tasks))) as pool:
        return list(pool.map(solo, tasks))


def bench(base_repo, tasks, slots, check, expected_exit, *, single: bool, score, clean_env):
    """Time the entire first trial and any recovery. Phase pairs are wall and CPU ms."""
    git_dir = Path(base_repo) / ".git"
    if not git_dir.is_dir() or git_dir.is_symlink():
        raise ValueError("expected a standalone fixture repository")
    if slots < 1 or not tasks or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("positive slots and distinct nonempty candidate set required")
    if not check or isinstance(check, (str, bytes)) or not 1 <= expected_exit <= 255:
        raise ValueError("supply check argv and a nonzero rejection exit status")
    with tempfile.TemporaryDirectory(prefix="real-git-first-") as td:
        root = Path(td)
        home, repo = root / "home", root / "repo"
        home.mkdir()
        env = clean_env(home)
        shutil.copytree(base_repo, repo, symlinks=True)
        base = run(["git", "rev-parse", "HEAD"], repo, env).stdout.strip()
        start = clock()
        pins, edits = author(repo, env, base, tasks)
        prepared = clock()
        trial = run(check, repo, env, check=False)
        tried = clock()
        if trial.returncode == 0:
            if any(t.get("should_fail") for t in tasks):
                raise RuntimeError("aggregate missed expected rejection")
            passed = [True] * len(tasks)
        elif trial.returncode == expected_exit:
            if single:
                passed = single_checks(repo, env, base, tasks, edits, check, expected_exit)
            else:
                passed = pooled_checks(root, repo, env, tasks, pins, slots, check, expected_exit)
        else:
            raise RuntimeError(f"unexpected aggregate status {trial.returncode}: "
                               f"{trial.stdout[-500:]} {trial.stderr[-500:]}")
        isolated = clock()
        accepted = [t["id"] for t, ok in zip(tasks, passed) if ok]
        rejected = [t["id"] for t, ok in zip(tasks, passed) if not ok]
        if trial.returncode:
            if not rejected:
                raise RuntimeError("combined failure with no solo rejections")
            # Disjoint paths allow the warm aggregate to retain every passing edit.
            remove = [t["file"] for t, ok in zip(tasks, passed) if not ok]
            run(["git", "--literal-pathspecs", "restore", "--source", base, "--", *remove], repo, env)
            if accepted:
                run(check, repo, env)
        if accepted:
            run(["git", "commit", "-q", "-a", "-m", "Integrate passing candidates"], repo, env)
        integrated = clock()
        backend = "git-single-aggregate-first" if single else "git-fast-import-aggregate-first"
        report = score(backend, root, repo, env, base, tasks, slots, accepted, rejected, [], start)
        report.update(candidate_commits=pins, solo_checks=len(tasks) if trial.returncode else 0,
                      trial_exit=trial.returncode, prep_ms=elapsed(start, prepared),
                      trial_ms=elapsed(prepared, tried), first_trial_ms=elapsed(start, tried),
                      isolation_ms=elapsed(tried, isolated), integrate_ms=elapsed(isolated, integrated))
        return report
