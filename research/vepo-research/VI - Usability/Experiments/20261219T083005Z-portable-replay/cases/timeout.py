"""Pause a fixture lease so a named MCP read times out before the save."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
expect_parent = bool(int(sys.argv[2]))
expect_guidance = bool(int(sys.argv[3]))
with tempfile.TemporaryDirectory(prefix="vfr-mcp-timeout-") as temp:
    root = Path(temp)
    repo = root / "repo"
    repo.mkdir()
    env = {key: value for key, value in os.environ.items() if not key.startswith("VEPO_")}
    env.update(VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_LEASE_AUTOSAVE_SECS="0", VEPO_TRACE_LOG="",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None):
        return subprocess.run(args, cwd=repo, env=env, text=True, capture_output=True,
                              input=payload, timeout=15, check=True).stdout.strip()

    def head():
        return json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json"))[0]["new_delta_id"]

    def events():
        return [json.loads(line) for f in (root / "data" / "events").glob("*.jsonl")
                for line in f.read_text().splitlines()]

    run("git", "init", "-q", "-b", "main")
    tree = run("git", "write-tree")
    base = run("git", "commit-tree", tree, payload="timeout fixture\n")
    run("git", "update-ref", "refs/heads/main", base)
    created = json.loads(run(binary, "slot", "create", "fixture", "--json"))
    original = created["delta_id"]
    lease = created["pid"]
    socket = Path(created["env"]["VEPO_LEASE_SOCK"])
    path = Path(created["path"]) / "pending.txt"
    stopped = False
    try:
        assert socket.is_socket()
        path.write_text("delayed fixture bytes\n")
        os.kill(lease, signal.SIGSTOP)
        stopped = True
        req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "vepo_read",
                          "arguments": {"delta": "fixture", "path": "pending.txt"}}}
        response = json.loads(run(binary, "mcp", payload=json.dumps(req) + "\n"))["result"]
        assert response["isError"] and "timed out" in response["content"][0]["text"], response
        message = response["content"][0]["text"]
        guidance = "lease may still save pending edits" in message and "verify the saved revision before retrying" in message
        assert guidance == expect_guidance, message
        assert head() == original
        before_resume = events()
        assert not any(ev["kind"] == "save" for ev in before_resume)
        tool, = [ev for ev in before_resume if ev.get("tool") == "vepo_read"]
        os.kill(lease, signal.SIGCONT)
        stopped = False
        # Listing waits on the same lease endpoint queued behind the checkpoint.
        assert any(slot["delta"] == "fixture" for slot in json.loads(run(binary, "slot", "ls", "--json")))
        current = head()
        assert current != original
        saved_file = json.loads(run(binary, "read", current, "pending.txt", "--json"))
        assert saved_file["content"] == "delayed fixture bytes\n"
        save, = [ev for ev in events() if ev["kind"] == "save"]
        assert save["outcome"] == "ok" and save["time"] > tool["time"]
        assert save.get("parent_op_id") == (tool["op_id"] if expect_parent else None)
        failures = json.loads(run(binary, "stats", "--all", "--json"))["failures_by_category"]
        assert sum(failures.values()) == 1
        print(json.dumps({"binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                          "tool_time": tool["time"], "save_time": save["time"],
                          "late_success": True, "guidance": guidance, "linked_checkpoint": int(save.get("parent_op_id") is not None),
                          "reported_failures": failures}))
    finally:
        if stopped:
            os.kill(lease, signal.SIGCONT)
        run(binary, "slot", "remove", "fixture")
