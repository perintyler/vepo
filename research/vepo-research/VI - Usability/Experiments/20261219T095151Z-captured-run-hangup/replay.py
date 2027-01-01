"""Interrupt a captured run in its private launcher group, then inspect the lease."""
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
name = sys.argv[2] if len(sys.argv) > 2 else "SIGHUP"
assert name in {"SIGHUP", "SIGINT"}
received = getattr(signal, name)
with tempfile.TemporaryDirectory(prefix="vfr-capture-hangup-") as directory:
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

    def active():
        return any(lease["delta"] == "fixture" for lease in
                   json.loads(run(binary, "slot", "ls", "--json").stdout))

    def head():
        return json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json").stdout)[0]["new_delta_id"]

    run("git", "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("base bytes\n")
    run("git", "add", "tracked.txt")
    tree = run("git", "write-tree").stdout.strip()
    start = run("git", "commit-tree", tree, payload="capture fixture\n").stdout.strip()
    run("git", "update-ref", "refs/heads/main", start)
    run(binary, "init")

    launcher_code = """
import json
import os
import subprocess
import sys

binary, script = sys.argv[1:]
slot = subprocess.run([binary, "slot", "create", "fixture", "--json"],
                      text=True, capture_output=True, check=True, timeout=20)
print(json.dumps(json.loads(slot.stdout)), flush=True)
os.execv(binary, [binary, "run", "fixture", "--", "/bin/sh", "-c", script])
"""
    program = """trap 'printf "RUN_CANCELED\\n"; exit 129' HUP
printf 'pending capture bytes\\n' > tracked.txt
printf 'RUN_READY %s\\n' "$$"
IFS= read -r waiter
"""
    program = program.replace(" HUP\n", " " + name.removeprefix("SIG") + "\n")
    launcher = subprocess.Popen([sys.executable, "-B", "-c", launcher_code, str(binary), program],
                                cwd=repo, env=env, start_new_session=True,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE)
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(launcher.stdout, selectors.EVENT_READ)
            pending_output = bytearray()
            deadline = time.monotonic() + 20
            while pending_output.count(b"\n") < 2:
                assert selector.select(timeout=max(0, deadline - time.monotonic())), "launcher was not ready"
                chunk = os.read(launcher.stdout.fileno(), 4096)
                assert chunk, launcher.stderr.read().decode(errors="replace")
                pending_output.extend(chunk)
        receipt, ready, _ = pending_output.split(b"\n", 2)
        slot = json.loads(receipt)
        label, child = ready.decode().split()
        assert label == "RUN_READY"
        worker_pid = int(child)
        assert os.getpgid(launcher.pid) == launcher.pid and launcher.pid != os.getpgrp()
        assert os.getpgid(worker_pid) == launcher.pid
        group_matches = os.getpgid(slot["pid"]) == launcher.pid
        before = head()
        assert before == slot["delta_id"]
        pending = Path(slot["path"]) / "tracked.txt"
        assert pending.read_text() == "pending capture bytes\n"

        os.killpg(launcher.pid, received)
        stdout, _ = launcher.communicate(timeout=10)
        assert launcher.returncode == -received
        assert b"RUN_CANCELED\n" in stdout
        deadline = time.monotonic() + 3
        alive = active()
        while group_matches and alive and time.monotonic() < deadline:
            time.sleep(0.02)
            alive = active()
        assert head() == before and pending.read_text() == "pending capture bytes\n"
        sync = run(binary, "slot", "sync", "fixture", "--json", check=False)
        saved_edit = False
        if sync.returncode == 0:
            current = json.loads(sync.stdout)["delta_id"]
            saved = json.loads(run(binary, "read", current, "tracked.txt", "--json").stdout)
            assert current != before and saved["content"] == pending.read_text()
            saved_edit = True
        print(json.dumps({
            "command_shared_launcher_group": True,
            "signal": name,
            "command_observed_signal": True,
            "launcher_exited_on_signal": True,
            "lease_shared_launcher_group": group_matches,
            "lease_active_after_signal": alive,
            "ref_unchanged_before_sync": True,
            "pending_bytes_preserved": True,
            "immutable_readback_after_sync": saved_edit,
        }))
    finally:
        if launcher.poll() is None:
            launcher.terminate()
            launcher.communicate(timeout=10)
        if active():
            run(binary, "slot", "remove", "fixture")
