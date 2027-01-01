"""Replay saved and live MCP reads with a lease whose autosave is disabled."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
want_parent = bool(int(sys.argv[2]))
with tempfile.TemporaryDirectory(prefix="vfr-mcp-attribution-") as temp:
    root = Path(temp)
    repo = root / "repo"
    repo.mkdir()
    env = {key: value for key, value in os.environ.items() if not key.startswith("VEPO_")}
    env.update(VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_LEASE_AUTOSAVE_SECS="0", VEPO_TRACE_LOG="",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None):
        result = subprocess.run(args, cwd=repo, env=env, text=True, capture_output=True,
                                input=payload, timeout=25, check=True)
        return result.stdout.strip()

    def mcp_read(target):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "vepo_read",
                              "arguments": {"delta": target, "path": "pending.txt"}}}
        return json.loads(run(binary, "mcp", payload=json.dumps(request) + "\n"))[
            "result"]["structuredContent"]

    def events():
        return [json.loads(line) for file in (root / "data" / "events").glob("*.jsonl")
                for line in file.read_text().splitlines()]

    run("git", "init", "-q", "-b", "main")
    tree = run("git", "write-tree")
    commit = run("git", "commit-tree", tree, payload="read checkpoint fixture\n")
    run("git", "update-ref", "refs/heads/main", commit)
    created = json.loads(run(binary, "slot", "create", "fixture", "--json"))
    old = created["delta_id"]
    try:
        (Path(created["path"]) / "pending.txt").write_text("uncheckpointed\n")
        assert mcp_read(old)["exists"] is False
        assert not any(e["kind"] == "save" for e in events())
        live = mcp_read("fixture")
        assert live["content"] == "uncheckpointed\n" and live["delta_id"] != old
        observed = events()
        save, = [e for e in observed if e["kind"] == "save"]
        saved_read, live_read = [e for e in observed if e.get("tool") == "vepo_read"]
        parent = save.get("parent_op_id")
        assert parent == (live_read["op_id"] if want_parent else None), (save, live_read)
        assert parent != saved_read["op_id"]
        (Path(created["path"]) / "pending.txt").write_text("telemetry disabled\n")
        env["VEPO_EVENTS"] = "off"
        disabled = mcp_read("fixture")
        assert disabled["content"] == "telemetry disabled\n"
        assert disabled["delta_id"] != live["delta_id"]
        assert events() == observed
        env.pop("VEPO_EVENTS")
        print(json.dumps({"binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                          "live_checkpoints": 1, "immutable_checkpoints": 0,
                          "linked_checkpoints": int(parent is not None), "disabled_events": 0}))
    finally:
        run(binary, "slot", "remove", "fixture")
