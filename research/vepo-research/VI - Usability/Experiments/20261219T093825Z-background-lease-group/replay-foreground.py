"""Check that an explicitly foreground Slot lease retains its caller group."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="vfr-foreground-lease-") as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    env.update(VEPO_DATA_DIR=str(root / "events"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_TRACE_LOG="", GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None):
        return subprocess.run(args, cwd=repo, env=env, input=payload, text=True,
                              capture_output=True, check=True, timeout=20).stdout

    run("git", "init", "-q", "-b", "main")
    empty = run("git", "write-tree").strip()
    oid = run("git", "commit-tree", empty, payload="foreground control\n").strip()
    run("git", "update-ref", "refs/heads/main", oid)
    run(binary, "init")
    run(binary, "new", "fixture")
    daemon = subprocess.Popen([binary, "lease", "start", "fixture", "--foreground"],
                              cwd=repo, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic() + 5
        while True:
            active = json.loads(run(binary, "slot", "ls", "--json"))
            if any(row["delta"] == "fixture" and row["pid"] == daemon.pid for row in active):
                break
            assert time.monotonic() < deadline and daemon.poll() is None, "foreground lease did not start"
            time.sleep(0.02)
        assert os.getpgid(daemon.pid) == os.getpgrp()
        run(binary, "slot", "remove", "fixture")
        assert daemon.wait(timeout=10) == 0
        print(json.dumps({"foreground_shared_caller_group": True, "normal_release": True}))
    finally:
        if daemon.poll() is None:
            daemon.terminate()
            daemon.wait(timeout=10)
