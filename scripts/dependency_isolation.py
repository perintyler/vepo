#!/usr/bin/env python3
"""Exercise real package managers with local packages and isolated Vepo caches."""

# Keep benchmark/QA runs out of the user's real ~/.local/share/vepo/events
import atexit as _vepo_atexit, os as _vepo_os, shutil as _vepo_shutil, tempfile as _vepo_tempfile
if not _vepo_os.environ.get("VEPO_DATA_DIR"):
    _vepo_data_dir = _vepo_tempfile.mkdtemp(prefix="vepo-bench-data-")
    _vepo_os.environ["VEPO_DATA_DIR"] = _vepo_data_dir
    _vepo_atexit.register(_vepo_shutil.rmtree, _vepo_data_dir, True)

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

LOCKS = {"npm": "package-lock.json", "pnpm": "pnpm-lock.yaml", "yarn": "yarn.lock", "bun": "bun.lock"}


def check(manager, binary):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = dict(os.environ, VEPO_SKELETON_DIR=str(root / "pool"), VEPO_DEP_CACHE_DIR=str(root / "deps"),
                   GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.org",
                   GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.org")
        for name in ("VEPO_DELTA", "VEPO_TASK", "VEPO_SLOT_DIR", "VEPO_LEASE_SOCK"):
            env.pop(name, None)

        def run(cwd, *argv):
            proc = subprocess.run(argv, cwd=cwd, env=env, text=True, capture_output=True, timeout=90)
            if proc.returncode:
                raise RuntimeError(f"{manager}: {argv} failed: {proc.stderr[-900:]} {proc.stdout[-400:]}")
            return proc.stdout.strip()

        for version in ("1", "2", "3"):
            repo = root / version
            repo.mkdir()
            for v in ("1", "2", "3"):
                pkg = repo / "packages" / v
                pkg.mkdir(parents=True)
                (pkg / "package.json").write_text(json.dumps({"name": "local-dep", "version": f"{v}.0.0"}))
                (pkg / "index.js").write_text(f"module.exports = '{v}'")
            (repo / "package.json").write_text(json.dumps({
                "name": "fixture", "private": True, "version": "1.0.0",
                "dependencies": {"local-dep": f"file:./packages/{version}"},
            }))
            (repo / ".gitignore").write_text("node_modules/\n")
            run(repo, manager, "install")

        host = root / "1"
        run(host, "git", "init", "-qb", "main")
        run(host, "git", "add", ".")
        run(host, "git", "commit", "-qm", "base")
        run(host, binary, "init")
        probe = ["node", "-p", "require('local-dep')"]
        for v in ("1", "2", "3"):
            run(host, binary, "new", f"env-{v}")
            if v != "1":
                for file in ("package.json", LOCKS[manager]):
                    run(host, binary, "edit", f"env-{v}", file, "--file", str(root / v / file))
        for v in ("2", "3", "2", "1"):
            actual = run(host, binary, "run", f"env-{v}", "--no-capture", "--", *probe)
            if actual != v or run(host, *probe) != "1":
                raise RuntimeError(f"{manager}: requested {v}, received {actual!r} or host changed")
        print(f"{manager}: runtime versions 2, 3, 2, 1 verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True)
    parser.add_argument("--managers", nargs="+", choices=list(LOCKS), default=list(LOCKS))
    args = parser.parse_args()
    for tool in args.managers:
        if not shutil.which(tool):
            raise SystemExit(f"{tool} unavailable")
        check(tool, args.vepo.resolve())
