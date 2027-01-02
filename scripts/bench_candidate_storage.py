#!/usr/bin/env python3
"""Measure retained single-file candidates on one local Git commit. Diagnostic only.

Run each arm in an empty directory on its own idle filesystem (a separate APFS
container or ext4 volume). Keep the source and result files outside that volume.
Match base, file, count and edits. Compare only identical verified tree lists.
Volume growth includes filesystem metadata and unrelated activity. Repeat in
alternating order with idle controls. This measures saved Deltas versus loose
Git objects and refs or (--pack-git) a separate candidate pack plus packed refs.
--no-git-reflogs disables Git reflogs before creating refs. --checkpoint-vepo
adds a separate sample after truncating the SQLite WAL and closing the connection.
The retained sample and live WAL logical byte count precede that checkpoint.
--tuned-git enables packing without reflogs, server metadata or bitmaps.
--checkpoint-seed enables both a post-init and a final checkpoint. This changes
the WAL trajectory. Compare its checkpointed endpoints separately from a live run.
No execution pool or landing is included. The measurement directory persists.
Vepo operation inspection and verification exports occur only after sampling.
Compressed Vepo operation rows require Python's compression.zstd module
(Python 3.14+) or the zstd CLI on PATH. Plain rows need neither decoder.
Replacement strings and needles appear verbatim in JSON. Use public inputs only.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import time
from contextlib import closing
from pathlib import Path

import bench_guard


def sample(root):
    """Free bytes on the whole filesystem. Preserve signed changes and noise."""
    os.sync()
    time.sleep(0.25)
    fs = os.statvfs(root)
    return fs.f_bfree * fs.f_frsize


EDITS = ("hash-comment", "slash-comment", "replace")


def decode_ops(raw):
    """Read the store's text or Zstandard-compressed JSON operation column."""
    if isinstance(raw, bytes) and raw.startswith(bytes.fromhex("28b52ffd")):
        try:
            from compression import zstd
        except ImportError:
            decoder = shutil.which("zstd")
            if not decoder:
                raise RuntimeError(
                    "Cannot audit compressed Vepo operations. Use Python 3.14+ with "
                    "compression.zstd or make the zstd CLI available on PATH."
                ) from None
            raw = subprocess.check_output([decoder, "-dq"], input=raw)
        else:
            raw = zstd.decompress(raw)
    return json.loads(raw)


def candidate_types(work, path, count):
    """One edit from an empty Delta per candidate, so every op belongs to path."""
    result = []
    uri = (work / ".vepo/vepo.db").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        for i in range(1, count + 1):
            row = db.execute(
                "SELECT d.ops_json FROM refs r JOIN deltas d ON d.id=r.delta_id WHERE r.name=?",
                (f"candidate-{i}",),
            ).fetchone()
            if not row:
                raise RuntimeError(f"missing Vepo candidate {i}")
            ops = decode_ops(row[0])
            if isinstance(ops, dict):  # IncrementalOpsPatch over an empty parent.
                if ops.get("del") or set(ops["set"]) != {path}:
                    raise RuntimeError(f"unexpected Vepo patch {i}")
                ops = ops["set"][path]
            if not ops or any(op["path"] != path for op in ops):
                raise RuntimeError(f"unexpected Vepo operations {i}")
            result.append([{"tier": op["tier"], "kind": op["op"]["kind"]} for op in ops])
    return result


def checkpoint(work):
    uri = (work / ".vepo/vepo.db").as_uri() + "?mode=rw"
    with closing(sqlite3.connect(uri, uri=True, timeout=0)) as db:
        result = db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
    if result != (0, 0, 0):
        raise RuntimeError(f"Vepo WAL checkpoint did not complete: {result}")
    return list(result)


def run(root, arm, repo, base, path, count, vepo="vepo", *, edit="hash-comment",
        needle=None, replacement=None, pack_git=False, checkpoint_vepo=False,
        no_git_reflogs=False, tuned_git=False, checkpoint_seed=False):
    root, repo = Path(root).resolve(), Path(repo).resolve(strict=True)
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError("root must be an existing empty directory")
    if arm not in ("git", "vepo") or count < 1:
        raise ValueError("expected git or vepo and a positive count")
    if not re.fullmatch("[0-9a-f]{40}", base):
        raise ValueError("base must be a full Git SHA-1 commit ID")
    if not path or path.startswith("-") or any(
        part in ("", ".", "..", ".git", ".vepo") for part in path.split("/")
    ):
        raise ValueError("expected a repository-relative file path")
    if edit not in EDITS:
        raise ValueError("unknown edit")
    if tuned_git:
        if arm != "git":
            raise ValueError("--tuned-git requires --arm git")
        pack_git = no_git_reflogs = True
    if checkpoint_seed:
        if arm != "vepo":
            raise ValueError("--checkpoint-seed requires --arm vepo")
        checkpoint_vepo = True
    if (pack_git or no_git_reflogs) and arm != "git":
        raise ValueError("--pack-git and --no-git-reflogs require --arm git")
    if checkpoint_vepo and arm != "vepo":
        raise ValueError("--checkpoint-vepo requires --arm vepo")
    if edit == "replace":
        if not needle or not replacement or "{n}" not in replacement or "\0" in needle + replacement:
            raise ValueError("replace needs a nonempty needle and a replacement containing {n}")
    elif needle is not None or replacement is not None:
        raise ValueError("needle and replacement require --edit replace")
    binary = None
    if arm == "vepo":
        binary = shutil.which(str(vepo))
        if not binary:
            raise ValueError("vepo executable not found")
        binary = Path(binary).resolve()

    bench_guard.watch_disk(root)
    work, home, tmp = root / "repo", root / "home", root / "tmp"
    env = dict(
        PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(tmp), LC_ALL="C",
        VEPO_DATA_DIR=str(home / "data"), VEPO_SKELETON_DIR=str(home / "pool"),
        VEPO_NO_SHIM="1", VEPO_EVENTS="off", GIT_CONFIG_NOSYSTEM="1",
        GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1",
        GIT_LITERAL_PATHSPECS="1", GIT_AUTHOR_NAME="Fixture",
        GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_NAME="Fixture",
        GIT_COMMITTER_EMAIL="fixture@example.invalid",
    )

    def cmd(*args, data=None, cwd=work):
        return subprocess.run(
            args, input=data, cwd=cwd, env=env, stdout=subprocess.PIPE, check=True,
        ).stdout

    def git(*args, data=None):
        return cmd("git", *args, data=data).decode().strip()

    def mode_at(revision, cwd=work):
        row = cmd("git", "ls-tree", "-z", revision, "--", path, cwd=cwd)
        info, _, name = row.partition(b"\t")
        mode = info.split(b" ", 1)[0]
        if name != path.encode() + b"\0" or mode not in (b"100644", b"100755"):
            raise ValueError("path must select one tracked regular file")
        return mode.decode()

    # Validate the pinned input, including overlapping matches and no-ops,
    # before creating anything inside the measurement directory.
    mode = mode_at(base, repo)
    original = cmd("git", "cat-file", "blob", f"{base}:{path}", cwd=repo)
    if b"\0" in original:
        raise ValueError("expected text source")
    text = original.decode("utf-8")
    if edit == "replace":
        start = text.find(needle)
        if start < 0 or text.find(needle, start + 1) >= 0:
            raise ValueError("needle must occur exactly once in the pinned source")
        if any(replacement.replace("{n}", str(n)) == needle for n in range(1, count + 1)):
            raise ValueError("replacement leaves a candidate unchanged")
        replacement.encode("utf-8")

    for directory in (work, home, tmp):
        directory.mkdir()
    cmd("git", "init", "-q", "-b", "main")
    cmd("git", "config", "gc.auto", "0")
    if no_git_reflogs:
        cmd("git", "config", "core.logAllRefUpdates", "false")
    # Import only this base into a self-contained object store, without
    # borrowing objects, indexes or configuration from the user's checkout.
    cmd("git", "fetch", "-q", "--no-tags", "--depth=1", repo.as_uri(), base)
    if git("cat-file", "-t", base) != "commit":
        raise ValueError("base must name a commit")
    cmd("git", "update-ref", "HEAD", base)
    # Apply the same pack policy at both endpoints. A local-only control
    # needs neither the published ref listing nor the server pack list.
    pack_options = ("-n", "-f", "--threads=1", "--no-write-bitmap-index") if tuned_git else ()
    if pack_git:
        # Keep the imported base out of the subsequent loose-object repack.
        cmd("git", "repack", "-ad", *pack_options)
        cmd("git", "pack-refs", "--all")
        packs = work / ".git/objects/pack"
        base_packs = set(packs.glob("*.pack"))
        if not base_packs:
            raise RuntimeError("missing baseline Git pack")
    version = git("--version")
    free = {"base": sample(root)}
    if binary:
        cmd(binary, "init")
    else:
        env["GIT_INDEX_FILE"] = str(tmp / "candidate.index")
        cmd("git", "read-tree", base)
    free["initialized"] = sample(root)
    checkpointed = {}
    if checkpoint_seed:
        checkpointed["checkpointed_seed_result"] = checkpoint(work)
        free["checkpointed_seed"] = sample(root)

    def candidates():
        for number in range(1, count + 1):
            if edit == "replace":
                content = text.replace(needle, replacement.replace("{n}", str(number))).encode()
            else:
                prefix = "#" if edit == "hash-comment" else "//"
                content = original + f"\n{prefix} candidate {number}\n".encode()
            yield f"candidate-{number}", content

    for name, content in candidates():
        if binary:
            cmd(binary, "new", name, "--base", base)
            cmd(binary, "edit", name, path, "--stdin", data=content)
        else:
            blob = git("hash-object", "-w", "--stdin", data=content)
            cmd("git", "update-index", "--add", "--cacheinfo", mode, blob, path)
            commit = git("commit-tree", git("write-tree"), "-p", base, "-m", name)
            cmd("git", "update-ref", f"refs/heads/{name}", commit)
    if pack_git:
        cmd("git", "repack", "-d", *pack_options)
        cmd("git", "pack-refs", "--all")
    free["retained"] = sample(root)

    # Opening SQLite can change its sidecars. Record both the volume and
    # the WAL before any audit connection opens, even in the default arm.
    live_wal_bytes = None
    if binary:
        try:
            live_wal_bytes = (work / ".vepo/vepo.db-wal").stat().st_size
        except FileNotFoundError:
            live_wal_bytes = 0
    if checkpoint_vepo:
        result = checkpoint(work)
        free["checkpointed"] = sample(root)
        baseline = free["checkpointed_seed"] if checkpoint_seed else free["initialized"]
        checkpointed.update(
            checkpoint_result=result,
            checkpointed_candidate_bytes=baseline - free["checkpointed"],
            checkpointed_total_bytes=free["base"] - free["checkpointed"],
        )

    packed_refs = 0
    if pack_git:
        if "count: 0" not in git("count-objects", "-v").splitlines():
            raise RuntimeError("expected no loose Git objects after repacking")
        if not base_packs < set(packs.glob("*.pack")):
            raise RuntimeError("candidate repack must preserve the base pack and add a new one")
        if tuned_git:
            if ((work / ".git/info/refs").exists() or (work / ".git/objects/info/packs").exists()
                    or any(packs.glob("*.bitmap"))):
                raise RuntimeError("unexpected server metadata or bitmap in tuned Git control")
        refs = (work / ".git/packed-refs").read_bytes().splitlines()
        packed_refs = sum(b" refs/heads/candidate-" in line for line in refs)
        if packed_refs != count or any((work / ".git/refs/heads").glob("candidate-*")):
            raise RuntimeError("expected all candidate refs packed")
    types = candidate_types(work, path, count) if binary else None

    trees = []
    for name, content in candidates():
        branch = f"refs/heads/{name}"
        if no_git_reflogs:
            log = subprocess.run(["git", "reflog", "exists", branch], cwd=work, env=env)
            if log.returncode != 1:
                raise RuntimeError(f"could not confirm absence of reflog for {branch}")
        if binary:
            cmd(binary, "export", name, "--branch", name)
        if (git("show", "-s", "--format=%P", branch) != base
                or cmd("git", "diff-tree", "--no-renames", "--no-commit-id",
                       "--name-only", "-r", "-z", base, branch, "--") != path.encode() + b"\0"
                or mode_at(branch) != mode
                or cmd("git", "cat-file", "blob", f"{branch}:{path}") != content):
            raise RuntimeError(f"unexpected candidate {name}")
        trees.append(git("rev-parse", f"{branch}^{{tree}}"))
    if git("rev-parse", "HEAD") != base:
        raise RuntimeError("fixture HEAD moved")
    return {
        "label": "diagnostic", "isolated_volume_required": True,
        "scope": "retained candidates only, no execution pool or landing",
        "platform": platform.platform(), "git": version,
        "vepo": cmd(binary, "--version").decode().strip() if binary else None,
        "vepo_sha256": hashlib.sha256(binary.read_bytes()).hexdigest() if binary else None,
        "arm": arm, "base": base, "path": path, "mode": mode, "count": count,
        "edit": edit, "needle": needle, "replacement": replacement,
        "tuned_git": tuned_git, "checkpoint_seed": checkpoint_seed,
        "checkpoint_vepo": checkpoint_vepo, "live_wal_bytes": live_wal_bytes,
        "no_git_reflogs": no_git_reflogs, **checkpointed,
        "candidate_types": types, "pack_git": pack_git, "packed_candidate_refs": packed_refs,
        "verified": len(trees), "trees": trees, "free_bytes": free,
        "candidate_bytes": free["initialized"] - free["retained"],
        "total_bytes": free["base"] - free["retained"],
        "load": bench_guard.record(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--arm", choices=["git", "vepo"], required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--vepo", default="vepo")
    parser.add_argument("--edit", choices=EDITS, default="hash-comment")
    parser.add_argument("--needle", help="unique text to replace")
    parser.add_argument("--replacement", help="literal template containing {n} for candidate number")
    parser.add_argument("--pack-git", action="store_true", help="pack loose Git candidates and refs")
    parser.add_argument("--no-git-reflogs", action="store_true", help="disable Git reflogs")
    parser.add_argument("--checkpoint-vepo", action="store_true",
                        help="also measure after a verified SQLite WAL checkpoint")
    parser.add_argument("--tuned-git", action="store_true",
                        help="pack without reflogs, server metadata or bitmaps using one thread")
    parser.add_argument("--checkpoint-seed", action="store_true",
                        help="checkpoint Vepo after init and at the end, comparing both checkpoints")
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("bench_candidate_storage", main))
