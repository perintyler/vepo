"""Use a real lease to measure whether a failed named read double-counts its save."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
wanted = int(sys.argv[2])
with tempfile.TemporaryDirectory(prefix="vfr-mcp-checkpoint-refusal-") as temp:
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
                              input=payload, timeout=25, check=True).stdout.strip()

    run("git", "init", "-q", "-b", "main")
    tree = run("git", "write-tree")
    base = run("git", "commit-tree", tree, payload="initial\n")
    changed = run("git", "commit-tree", tree, "-p", base, payload="different head\n")
    run("git", "update-ref", "refs/heads/main", base)
    run("git", "update-ref", "refs/heads/other", changed)
    created = json.loads(run(binary, "slot", "create", "fixture", "--json"))
    slot = Path(created["path"])
    try:
        run("git", "-C", slot, "checkout", "--detach", changed)
        req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "vepo_read",
                          "arguments": {"delta": "fixture", "path": "pending.txt"}}}
        result = json.loads(run(binary, "mcp", payload=json.dumps(req) + "\n"))["result"]
        assert result["isError"] and "Live checkpoint failed" in result["content"][0]["text"]
        raw = [json.loads(line) for file in (root / "data" / "events").glob("*.jsonl")
               for line in file.read_text().splitlines()]
        save, = [ev for ev in raw if ev["kind"] == "save"]
        read, = [ev for ev in raw if ev.get("tool") == "vepo_read"]
        assert save["outcome"] == "head_moved"
        assert save.get("parent_op_id") == (read["op_id"] if wanted == 1 else None)
        counts = json.loads(run(binary, "stats", "--all", "--json"))["failures_by_category"]
        assert sum(counts.values()) == wanted, (counts, save, read)
        latest = json.loads(run(binary, "op", "log", "--ref", "fixture", "-l", "1", "--json"))[0]
        assert latest["new_delta_id"] == created["delta_id"]
        print(json.dumps({"failed_save_events": 1, "failed_tool_events": 1, "reported_failures": counts}))
    finally:
        run("git", "-C", slot, "checkout", "--detach", base)
        run(binary, "slot", "remove", "fixture")
