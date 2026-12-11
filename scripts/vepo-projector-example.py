#!/usr/bin/env python3
"""Reference vepo External Projector Plugin (`--backend plugin:"python3 scripts/vepo-projector-example.py"`).

Demonstrates Protocol v1 over stdio JSON so you can plug in Firecracker, E2B,
Fly.io Sprites, Modal, Docker, or any remote GPU sandbox as a `vepo` backend
while keeping vepo's Split-Plane Classifier and Tree-sitter semantic lifter.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    req = json.loads(sys.stdin.read())
    repo_root = Path(req["repo_root"])
    work = Path(tempfile.mkdtemp(prefix="vepo-plugin-run-"))
    try:
        # 1. Materialize base repo at `base_oid` (in cloud/VM plugins, resume a pre-warmed snapshot instead)
        subprocess.run(
            ["git", "-C", str(repo_root), "archive", req["base_oid"]],
            stdout=subprocess.PIPE,
            check=True,
        )
        p_arch = subprocess.Popen(
            ["git", "-C", str(repo_root), "archive", req["base_oid"]],
            stdout=subprocess.PIPE,
        )
        subprocess.run(["tar", "-x", "-C", str(work)], stdin=p_arch.stdout, check=True)
        p_arch.wait()

        # 2. Apply Delta files & deletes
        for rel in req.get("deletes", []):
            p = work / rel
            if p.exists():
                p.unlink()
        for f in req.get("files", []):
            dst = work / f["path"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(base64.b64decode(f["content_b64"]))
            if f.get("executable"):
                dst.chmod(0o755)

        before = {}
        for root, _, files in os.walk(work):
            for fn in files:
                fp = Path(root) / fn
                rel = fp.relative_to(work).as_posix()
                before[rel] = fp.read_bytes()

        # 3. Execute command inside the isolated workspace
        env = os.environ.copy()
        env.update(req.get("env", {}))
        proc = subprocess.run(
            [req["program"], *req.get("args", [])],
            cwd=work,
            env=env,
            capture_output=True,
            text=True,
        )

        # 4. Collect changed/deleted files to hand back to vepo's Split-Plane + Tree-sitter lifter
        writes = []
        deletes = []
        if req.get("capture_writes", True):
            after = set()
            for root, _, files in os.walk(work):
                for fn in files:
                    fp = Path(root) / fn
                    rel = fp.relative_to(work).as_posix()
                    after.add(rel)
                    data = fp.read_bytes()
                    if before.get(rel) != data:
                        writes.append(
                            {
                                "path": rel,
                                "content_b64": base64.b64encode(data).decode("ascii"),
                                "executable": os.access(fp, os.X_OK),
                            }
                        )
            for rel in before:
                if rel not in after:
                    deletes.append(rel)

        resp = {
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "writes": writes,
            "deletes": deletes,
        }
        sys.stdout.write(json.dumps(resp))
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
