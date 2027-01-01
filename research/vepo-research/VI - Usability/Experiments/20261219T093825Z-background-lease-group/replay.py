"""Check whether a background lease survives a hangup of its private launcher group."""
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
import time

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="vfr-lease-group-") as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    env.update(VEPO_DATA_DIR=str(root / "events"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_LEASE_AUTOSAVE_SECS="0", VEPO_TRACE_LOG="",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None, check=True):
        return subprocess.run(args, cwd=repo, env=env, input=payload, text=True,
                              capture_output=True, check=check, timeout=20)

    def head():
        return json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json").stdout)[0]["new_delta_id"]

    def lease_active():
        active = json.loads(run(binary, "slot", "ls", "--json").stdout)
        return any(item["delta"] == "fixture" for item in active)

    run("git", "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("base bytes\n")
    run("git", "add", "tracked.txt")
    tree = run("git", "write-tree").stdout.strip()
    base = run("git", "commit-tree", tree, payload="fixture\n").stdout.strip()
    run("git", "update-ref", "refs/heads/main", base)
    run(binary, "init")
    launcher_code = """
import json
import subprocess
import sys

result = subprocess.run([sys.argv[1], "slot", "create", "fixture", "--json"],
                        text=True, capture_output=True, check=True, timeout=20)
print(json.dumps(json.loads(result.stdout)), flush=True)
sys.stdin.readline()
"""
    launcher = subprocess.Popen([sys.executable, "-B", "-c", launcher_code, str(binary)],
                                cwd=repo, env=env, start_new_session=True,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(launcher.stdout, selectors.EVENT_READ)
            assert selector.select(timeout=25), "private launcher produced no Slot receipt"
            line = launcher.stdout.readline()
        assert line, launcher.stderr.read()
        slot = json.loads(line)
        assert slot["delta"] == "fixture"
        assert os.getpgid(launcher.pid) == launcher.pid and launcher.pid != os.getpgrp()
        daemon_group = os.getpgid(slot["pid"])
        shared_group = daemon_group == launcher.pid
        assert lease_active()
        pending = Path(slot["path"]) / "tracked.txt"
        pending.write_text("pending lease bytes\n")
        before = head()
        assert before == slot["delta_id"]

        os.killpg(launcher.pid, signal.SIGHUP)
        assert launcher.wait(timeout=10) == -signal.SIGHUP
        deadline = time.monotonic() + 3
        active = lease_active()
        while shared_group and active and time.monotonic() < deadline:
            time.sleep(0.02)
            active = lease_active()
        unchanged_before_sync = head() == before
        assert unchanged_before_sync and pending.read_text() == "pending lease bytes\n"
        sync = run(binary, "slot", "sync", "fixture", "--json", check=False)
        saved = None
        if sync.returncode == 0:
            result = json.loads(sync.stdout)
            saved = json.loads(run(binary, "read", result["delta_id"], "tracked.txt", "--json").stdout)
            assert saved["content"] == pending.read_text() and result["delta_id"] != before
        print(json.dumps({
            "lease_shared_launcher_group": shared_group,
            "lease_active_after_hangup": active,
            "ref_unchanged_before_sync": unchanged_before_sync,
            "pending_bytes_preserved": True,
            "sync_success": sync.returncode == 0,
            "immutable_readback": saved is not None,
        }))
    finally:
        if launcher.poll() is None:
            launcher.terminate()
            launcher.wait(timeout=10)
        if lease_active():
            run(binary, "slot", "remove", "fixture")
