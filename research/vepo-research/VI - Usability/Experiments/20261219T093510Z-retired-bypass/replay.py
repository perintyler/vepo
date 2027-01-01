"""Observe bypass evidence from a private live lease and its retained environment."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="vfr-bypass-release-") as directory:
    root = Path(directory)
    repo = root / "owner"
    outside = root / "other"
    env = {key: val for key, val in os.environ.items()
           if not key.startswith(("VEPO_", "GIT_"))}
    env.update(VEPO_SKELETON_DIR=str(root / "slots"), VEPO_DATA_DIR=str(root / "setup"),
               VEPO_TRACE_LOG="", GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, cwd=repo, bindings=None, stream=None, payload=None):
        scope = env | (bindings or {})
        if stream:
            scope["VEPO_DATA_DIR"] = str(root / stream)
        result = subprocess.run(args, cwd=cwd, env=scope, input=payload, text=True,
                                capture_output=True, timeout=30)
        assert result.returncode == 0, (result.args, result.stdout, result.stderr)
        return result.stdout

    for path in (repo, outside):
        path.mkdir()
        run("git", "init", "-q", "-b", "main", cwd=path)
        (path / "tracked.txt").write_text("bypass fixture\n")
        run("git", "add", "tracked.txt", cwd=path)
        tree = run("git", "write-tree", cwd=path).strip()
        base = run("git", "commit-tree", tree, cwd=path, payload="fixture\n").strip()
        run("git", "update-ref", "refs/heads/main", base, cwd=path)
        run(binary, "init", cwd=path)

    active = json.loads(run(binary, "slot", "create", "fixture", "--json"))
    slot = Path(active["path"])
    socket = Path(active["env"]["VEPO_LEASE_SOCK"])
    binding = active["env"]
    assert socket.is_socket()
    mcp = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n"

    def cli(label, cwd, variables):
        run(binary, "ls", "fixture", cwd=cwd, bindings=variables, stream=label)

    def server(label, cwd, variables):
        run(binary, "mcp", cwd=cwd, bindings=variables, stream=label, payload=mcp)

    try:
        cli("live_cli_inside", slot, binding)
        cli("live_cli_host", repo, binding)
        server("live_mcp_host", repo, binding)
        server("live_mcp_outside", outside, binding)
    finally:
        run(binary, "slot", "remove", "fixture")
    assert not socket.exists()
    assert not json.loads(run(binary, "slot", "ls", "--json"))
    cli("retired_cli_host", repo, binding)
    server("retired_mcp_host", repo, binding)
    cli("unbound_cli_host", repo, {})
    names = ("live_cli_inside", "live_cli_host", "live_mcp_host", "live_mcp_outside",
             "retired_cli_host", "retired_mcp_host", "unbound_cli_host")
    summary = {}
    for label in names:
        rows = [json.loads(line) for events in (root / label / "events").glob("*.jsonl")
                for line in events.read_text().splitlines()]
        parents = {row.get("op_id"): row.get("command") or row.get("tool")
                   for row in rows if row.get("kind") in {"command", "mcp_tool"}}
        summary[label] = [{"surface": row["surface"], "operation": parents.get(row.get("parent_op_id"))}
                          for row in rows if row.get("kind") == "slot_bypass"]
    print(json.dumps(summary, indent=2))
