"""Run in a Git repository containing the pinned objects. Pass a fresh output directory."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

OLD = "866f930da5bad758b23e8e90d62bfdc49a3c9c6b"
DRAFT = "7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2"
BASE = "6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b"
MANAGER = "crates/vepo-cli/src/workspace_mgr.rs"
TESTS = "crates/vepo-cli/tests/workspace_switch.rs"
SHARED = "crates/vepo-project/src/reconcile.rs"
POOL = b"#[cfg(unix)]\npub(crate) mod pool;\n"


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data)


def tree():
    return git("write-tree").decode().strip()


def select_workspace():
    git("read-tree", OLD)
    entries = git("ls-tree", DRAFT, "--", MANAGER, TESTS, SHARED)
    shared = git("show", f"{DRAFT}:{SHARED}")
    if shared.count(POOL) != 1 or len(entries.splitlines()) != 3:
        raise SystemExit("Unexpected draft layout")
    old_blob = git("rev-parse", f"{DRAFT}:{SHARED}").strip()
    new_blob = git("hash-object", "-w", "--stdin", data=shared.replace(POOL, b"")).strip()
    git("update-index", "--index-info", data=entries.replace(old_blob, new_blob))
    return tree()


def merge(base, change, ancestor=OLD):
    try:
        result = git("merge-tree", "--write-tree", f"--merge-base={ancestor}", base, change)
        return result.decode().strip()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.output.decode() or "merge-tree failed") from None


def emit(path, before, after):
    patch = git("diff", "--binary", "--no-renames", before, after)
    if tree() != before:
        raise SystemExit("Unexpected starting tree")
    git("apply", "--cached", "--allow-empty", "-", data=patch)
    if tree() != after:
        raise SystemExit("Patch replay mismatch")
    path.write_bytes(patch)
    print(path, after, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--parent-patch", type=Path)
    args = parser.parse_args()
    base = git("rev-parse", "--verify", f"{args.base}^{{commit}}").decode().strip()
    objects = git("rev-parse", "--path-format=absolute", "--git-path", "objects").decode().strip()
    args.out.mkdir()
    with tempfile.TemporaryDirectory() as scratch:
        git("init", "--bare", "-q", scratch)
        os.environ.update(
            GIT_DIR=scratch,
            GIT_ALTERNATE_OBJECT_DIRECTORIES=objects,
            GIT_INDEX_FILE=str(Path(scratch) / "index"),
        )
        workspace = select_workspace()
        print("Selected tree on original parent", workspace)
        first = merge(base, workspace)
        git("read-tree", base)
        parent = tree()
        if args.parent_patch:
            git("apply", "--cached", "-", data=args.parent_patch.read_bytes())
            changed = tree()
            print("Changed parent", changed)
            moved = merge(changed, workspace)
            if moved != merge(changed, first, parent):
                raise SystemExit("Transfer disagrees with replay of the frozen slice")
            if merge(parent, moved, first) != changed:
                raise SystemExit("Removing the slice did not recover the changed parent")
            emit(args.out / "moved.patch", changed, moved)
            # A conflict in the remainder must leave the workspace patch available.
            merge(moved, merge(base, DRAFT), first)
            print("The remainder also merges cleanly")
            return
        emit(args.out / "first.patch", parent, first)
        emit(args.out / "rest.patch", first, merge(base, DRAFT))


if __name__ == "__main__":
    main()
