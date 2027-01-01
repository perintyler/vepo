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

    def malformed_grep():
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "vepo_grep",
                              "arguments": {"delta": "fixture", "pattern": "["}}}
        return json.loads(run(binary, "mcp", payload=json.dumps(request) + "\n"))["result"]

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
        response = malformed_grep()
        assert response["isError"] and "regex" in response["content"][0]["text"]
        recorded = events()
        save, = [e for e in recorded if e["kind"] == "save"]
        grep, = [e for e in recorded if e.get("tool") == "vepo_grep"]
        assert save["outcome"] == "ok" and grep["outcome"] != "ok"
        assert save.get("parent_op_id") == (grep["op_id"] if want_parent else None)
        latest = json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json"))[0]
        after = latest["new_delta_id"]
        assert after != old
        saved = json.loads(run(binary, "read", after, "pending.txt", "--json"))
        assert saved["content"] == "uncheckpointed\n"
        stats = json.loads(run(binary, "stats", "--all", "--json"))
        assert sum(stats["failures_by_category"].values()) == 1
        print(json.dumps({"binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                          "save_success": True, "grep_failed": True,
                          "linked_checkpoint": int(save.get("parent_op_id") is not None)}))
    finally:
        run(binary, "slot", "remove", "fixture")
