#!/usr/bin/env python3
"""Measure retained single-file candidates on one local Git commit. Diagnostic only.

Run each arm in an empty directory on its own idle filesystem (a separate APFS
container or ext4 volume). Keep the source and result files outside that volume.
Use the same --base, --path and --count, and compare only matching tree lists.
Volume growth includes filesystem metadata and unrelated activity. Repeat in
alternating order with idle controls. This measures loose Git objects and refs
versus saved Deltas, excluding pools, execution, integration and compaction.
The fixture remains under --root. Vepo verification exports occur after sampling.
"""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import time
from pathlib import Path

import bench_guard


def sample(root):
    """Free bytes on the whole filesystem. Preserve signed changes and noise."""
    os.sync()
    time.sleep(0.25)
    fs = os.statvfs(root)
    return fs.f_bfree * fs.f_frsize


def run(root, arm, repo, base, path, count, vepo="vepo"):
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
    binary = None
    if arm == "vepo":
        binary = shutil.which(str(vepo))
        if not binary:
            raise ValueError("vepo executable not found")
        binary = Path(binary).resolve()

    bench_guard.watch_disk(root)
    work, home, tmp = root / "repo", root / "home", root / "tmp"
    for directory in (work, home, tmp):
        directory.mkdir()
    env = dict(
        PATH=os.environ["PATH"], HOME=str(home), TMPDIR=str(tmp),
        VEPO_DATA_DIR=str(home / "data"), VEPO_SKELETON_DIR=str(home / "pool"),
        VEPO_NO_SHIM="1", VEPO_EVENTS="off", GIT_CONFIG_NOSYSTEM="1",
        GIT_LITERAL_PATHSPECS="1", GIT_AUTHOR_NAME="Fixture",
        GIT_AUTHOR_EMAIL="fixture@example.invalid", GIT_COMMITTER_NAME="Fixture",
        GIT_COMMITTER_EMAIL="fixture@example.invalid",
    )

    def cmd(*args, data=None):
        return subprocess.run(
            args, input=data, cwd=work, env=env, stdout=subprocess.PIPE, check=True,
        ).stdout

    def git(*args, data=None):
        return cmd("git", *args, data=data).decode().strip()

    def mode_at(revision):
        row = cmd("git", "ls-tree", "-z", revision, "--", path)
        info, _, name = row.partition(b"\t")
        mode = info.split(b" ", 1)[0]
        if name != path.encode() + b"\0" or mode not in (b"100644", b"100755"):
            raise ValueError("path must select one tracked regular file")
        return mode.decode()

    cmd("git", "init", "-q", "-b", "main")
    cmd("git", "config", "gc.auto", "0")
    # Import only this base into a self-contained object store, without
    # borrowing objects, indexes or configuration from the user's checkout.
    cmd("git", "fetch", "-q", "--no-tags", "--depth=1", repo.as_uri(), base)
    if git("cat-file", "-t", base) != "commit":
        raise ValueError("base must name a commit")
    cmd("git", "update-ref", "HEAD", base)
    mode = mode_at(base)
    original = cmd("git", "cat-file", "blob", f"{base}:{path}")
    if b"\0" in original:
        raise ValueError("expected text source")
    original.decode("utf-8")
    version = git("--version")
    free = {"base": sample(root)}
    if binary:
        cmd(binary, "init")
    else:
        env["GIT_INDEX_FILE"] = str(tmp / "candidate.index")
        cmd("git", "read-tree", base)
    free["initialized"] = sample(root)

    def candidates():
        for number in range(1, count + 1):
            yield f"candidate-{number}", original + f"\n# candidate {number}\n".encode()

    for name, content in candidates():
        if binary:
            cmd(binary, "new", name, "--base", base)
            cmd(binary, "edit", name, path, "--stdin", data=content)
        else:
            blob = git("hash-object", "-w", "--stdin", data=content)
            cmd("git", "update-index", "--add", "--cacheinfo", mode, blob, path)
            commit = git("commit-tree", git("write-tree"), "-p", base, "-m", name)
            cmd("git", "update-ref", f"refs/heads/{name}", commit)
    free["retained"] = sample(root)

    trees = []
    for name, content in candidates():
        branch = f"refs/heads/{name}"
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
    print(json.dumps(run(**vars(parser.parse_args())), indent=2))


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("bench_candidate_storage", main))
