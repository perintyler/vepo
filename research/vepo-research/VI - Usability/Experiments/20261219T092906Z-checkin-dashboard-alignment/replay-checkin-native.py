"""Compare dashboard responses to real pinned CLI and mixed-version MCP events."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

pinned, dirty, installed, candidate, binding_path = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
with tempfile.TemporaryDirectory(prefix="vfr-usage-native-") as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    receipt = root / "Operations" / "Runs" / "algebra" / "test"
    receipt.mkdir(parents=True)
    work = receipt / "work"
    ref = "fixture-algebra"
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
    env.update(VEPO_SKELETON_DIR=str(root / "slots"), VEPO_DATA_DIR=str(root / "setup"),
               VEPO_TRACE_LOG="", GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None, attributed=False):
        scope = env | ({"VEPO_DATA_DIR": str(work)} if attributed else {})
        result = subprocess.run(args, cwd=repo, env=scope, input=payload,
                                text=True, capture_output=True, check=True, timeout=30)
        return result.stdout

    private_bin = root / "bin"
    private_bin.mkdir()
    (private_bin / "vepo").symlink_to(pinned)
    env["PATH"] = str(private_bin) + os.pathsep + env["PATH"]

    run("git", "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("native fixture bytes\n")
    (repo / "vepo.toml").write_text('backend = "auto"\n')
    run("git", "add", "tracked.txt", "vepo.toml")
    tree = run("git", "write-tree").strip()
    head = run("git", "commit-tree", tree, payload="usage evidence fixture\n").strip()
    run("git", "update-ref", "refs/heads/main", head)
    run(pinned, "init")
    run(pinned, "new", ref)
    observed = json.loads(run(pinned, "read", ref, "tracked.txt", "--json", attributed=True))
    delta_id = observed["delta_id"]
    assert observed["content"] == "native fixture bytes\n"
    launch = dict(role="algebra", ref=ref, head=delta_id, model="test-model", effort="high",
                  build={"sha": "2bb27f6", "dirty": False})
    checkin = dict(role="algebra", ref=ref, run=receipt.name, model="test-model", effort="high",
                   thread="6ce64f78-84fe-466a-9fb4-7eaa0cb7ccbd", cli_id=delta_id, mcp_id=delta_id)
    (receipt / "verified.json").write_text(json.dumps(launch))
    (receipt / "checkin.json").write_text(json.dumps(checkin))
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
               "params": {"name": "vepo_read", "arguments": {"delta": ref, "path": "tracked.txt"}}}

    def mcp_read(binary):
        response = json.loads(run(binary, "mcp", payload=json.dumps(request) + "\n", attributed=True))
        result = response["result"]
        assert not result.get("isError"), response
        details = result.get("structuredContent") or json.loads(result["content"][0]["text"])
        assert details["delta_id"] == delta_id and details["content"] == observed["content"]

    def checkin_read_gate():
        script = """
import importlib.util
import json
from pathlib import Path
import sys

path, run, ref, revision, build = sys.argv[1:]
spec = importlib.util.spec_from_file_location("binding", path)
binding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(binding)
try:
    actual = binding.confirm_reads(Path(run), ref, revision, revision, json.loads(build))
except SystemExit as error:
    print(json.dumps({"accepted": False, "message": str(error)}))
else:
    print(json.dumps({"accepted": True, "delta_id": actual}))
"""
        return json.loads(run(sys.executable, "-B", "-c", script, binding_path,
                              receipt, ref, delta_id, json.dumps(launch["build"]), attributed=True))

    def summaries():
        selection = []
        for label, source in [("installed", installed), ("candidate", candidate)]:
            code = """
import importlib.util
import json
from pathlib import Path
import sys

spec = importlib.util.spec_from_file_location("usage", sys.argv[1])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
row = module.summary("algebra", Path(sys.argv[2]))
print(json.dumps({key:row[key] for key in ("alerts", "builds", "counts", "operations")}))
"""
            measured = json.loads(run(sys.executable, "-B", "-c", code, source, receipt))
            selection.append({"dashboard": label, **measured})
        return selection

    mcp_read(dirty)
    first = summaries()
    dirty_gate = checkin_read_gate()
    mcp_read(pinned)
    second = summaries()
    clean_gate = checkin_read_gate()
    missing = "no successful MCP revision read observed"
    assert first[0]["alerts"] == ["build mismatch"], first
    assert first[1]["alerts"] == [missing, "build mismatch"], first
    assert first[0]["counts"] == first[1]["counts"] == {"command": 1, "mcp_tool": 1}, first
    assert second[0]["alerts"] == second[1]["alerts"] == ["build mismatch"], second
    assert second[0]["counts"] == second[1]["counts"] == {"command": 2, "mcp_tool": 2}, second
    assert not dirty_gate["accepted"] and dirty_gate["message"] == (
        "Missing successful runtime read evidence for [('mcp_tool', 'vepo_read')]"
    ), dirty_gate
    assert clean_gate == {"accepted": True, "delta_id": delta_id}, clean_gate
    print(json.dumps({"dirty_mcp_only": {"dashboard": first, "read_gate": dirty_gate},
                      "clean_mcp_added": {"dashboard": second, "read_gate": clean_gate}}, indent=2))
