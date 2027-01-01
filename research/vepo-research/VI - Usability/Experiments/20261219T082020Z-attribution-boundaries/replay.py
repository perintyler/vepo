"""Hold two named MCP view operations open against one disposable lease endpoint."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time

binary = Path(sys.argv[1]).resolve(strict=True)
expect_parents = bool(int(sys.argv[2]))
with tempfile.TemporaryDirectory(prefix="vfr-overlap-") as temp:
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

    def mcp(tool, arguments):
        req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": tool, "arguments": {"delta": "fixture", **arguments}}}
        return json.loads(run(binary, "mcp", payload=json.dumps(req) + "\n"))["result"]

    run("git", "init", "-q", "-b", "main")
    tree = run("git", "write-tree")
    commit = run("git", "commit-tree", tree, payload="overlap fixture\n")
    run("git", "update-ref", "refs/heads/main", commit)
    created = json.loads(run(binary, "slot", "create", "fixture", "--json"))
    endpoint = Path(created["env"]["VEPO_LEASE_SOCK"])
    os.kill(created["pid"], signal.SIGKILL)
    deadline = time.monotonic() + 3
    while True:
        with socket.socket(socket.AF_UNIX) as sock:
            try:
                sock.connect(str(endpoint))
            except (FileNotFoundError, ConnectionRefusedError):
                break
        assert time.monotonic() < deadline
        time.sleep(0.01)
    endpoint.unlink(missing_ok=True)

    actual_parents = []

    def accept(server):
        conn, _ = server.accept()
        conn.settimeout(1)
        with conn.makefile("rb") as request:
            data = json.loads(request.readline())
        assert data["op"] == "checkpoint" and data["capture"]
        actual_parents.append(data.get("run_id"))
        return conn

    try:
        with socket.socket(socket.AF_UNIX) as server, concurrent.futures.ThreadPoolExecutor(2) as pool:
            server.bind(str(endpoint))
            server.listen()
            server.settimeout(1)
            start = pool.submit(mcp, "vepo_read", {"path": "a.txt"})
            with accept(server) as first:
                # The second caller is admitted while the first awaits a reply.
                second = pool.submit(mcp, "vepo_grep", {"pattern": "fixture"})
                with accept(server) as next_conn:
                    assert not start.done() and not second.done()
                    next_conn.sendall(b'{"ok":false,"error":"fixture second refusal"}\n')
                    first.sendall(b'{"ok":false,"error":"fixture first refusal"}\n')
            one = start.result()
            two = second.result()
        assert one["isError"] and "fixture first refusal" in one["content"][0]["text"]
        assert two["isError"] and "fixture second refusal" in two["content"][0]["text"]
        log = [json.loads(line) for f in (root / "data" / "events").glob("*.jsonl")
               for line in f.read_text().splitlines()]
        ids = {ev["tool"]: ev["op_id"] for ev in log if ev["kind"] == "mcp_tool"}
        assert set(ids) == {"vepo_read", "vepo_grep"} and len(set(ids.values())) == 2
        assert not any(e["kind"] == "save" for e in log)
        expected = [ids["vepo_read"], ids["vepo_grep"]] if expect_parents else [None, None]
        assert actual_parents == expected, (actual_parents, expected)
        print(json.dumps({"binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
                          "concurrent_requests": 2, "matched_wire_parents": sum(x is not None for x in actual_parents),
                          "save_events": 0, "independent_refusals": 2}))
    finally:
        endpoint.unlink(missing_ok=True)
