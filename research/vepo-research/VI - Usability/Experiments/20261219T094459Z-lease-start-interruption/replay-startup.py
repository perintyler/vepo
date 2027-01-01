"""Interrupt a private launcher at the debug lease-bound barrier and inspect retry."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="vfr-retry-startup-") as directory:
    root = Path(directory)
    repo = root / "repo"
    barriers = root / "barriers"
    repo.mkdir()
    barriers.mkdir()
    for stage in ("lease-bind", "lease-close"):
        (barriers / f"{stage}.release").touch()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    env.update(VEPO_DATA_DIR=str(root / "events"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_TRACE_LOG="", VEPO_LEASE_AUTOSAVE_SECS="0",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None):
        return subprocess.run(args, cwd=repo, env=env, input=payload, capture_output=True,
                              text=True, timeout=25, check=True).stdout

    def delta_id():
        return json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json"))[0]["new_delta_id"]

    def leases():
        return [lease for lease in json.loads(run(binary, "slot", "ls", "--json"))
                if lease["delta"] == "fixture"]

    run("git", "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("fixture base bytes\n")
    run("git", "add", "tracked.txt")
    tree = run("git", "write-tree").strip()
    oid = run("git", "commit-tree", tree, payload="fixture\n").strip()
    run("git", "update-ref", "refs/heads/main", oid)
    run(binary, "init")
    run(binary, "new", "fixture")
    before = delta_id()
    launcher = subprocess.Popen([binary, "slot", "create", "fixture", "--json"],
                                cwd=repo, env=env | {"VEPO_TEST_PUBLISH_BARRIER": str(barriers)},
                                start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    release = barriers / "lease-bound.release"
    try:
        deadline = time.monotonic() + 15
        reached = barriers / "lease-bound.reached"
        while not reached.exists():
            assert time.monotonic() < deadline and launcher.poll() is None, "debug barrier was not reached"
            time.sleep(0.02)
        assert launcher.poll() is None
        record_file, = (repo / ".vepo" / "leases").glob("*.json")
        registered = json.loads(record_file.read_text())
        assert registered["delta"] == "fixture"
        daemon_pid = registered["pid"]
        assert os.getpgid(launcher.pid) == launcher.pid and launcher.pid != os.getpgrp()
        shared_group = os.getpgid(daemon_pid) == launcher.pid
        os.killpg(launcher.pid, signal.SIGHUP)
        assert launcher.wait(timeout=10) == -signal.SIGHUP
        release.touch()
        retry = json.loads(run(binary, "slot", "create", "fixture", "--json"))
        current, = leases()
        assert current["pid"] == retry["pid"]
        assert retry["delta_id"] == delta_id() == before
        content = json.loads(run(binary, "read", before, "tracked.txt", "--json"))["content"]
        assert content == "fixture base bytes\n"
        print(json.dumps({
            "first_daemon_shared_launcher_group": shared_group,
            "retry_reused_first_daemon": retry["pid"] == daemon_pid,
            "retry_reported_active_reuse": retry["reused"],
            "one_reachable_lease": True,
            "ref_unchanged": True,
        }))
    finally:
        release.touch()
        if launcher.poll() is None:
            launcher.terminate()
            launcher.wait(timeout=10)
        if leases():
            run(binary, "slot", "remove", "fixture")
