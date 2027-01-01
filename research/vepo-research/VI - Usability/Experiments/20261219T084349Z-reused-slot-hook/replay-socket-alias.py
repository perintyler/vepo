"""Exercise the native checkpoint hook on a reused physical Slot in a private repository."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix="vfr-hook-reuse-") as directory:
    root = Path(directory)
    repo = root / "repo"
    repo.mkdir()
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("VEPO_", "GIT_"))}
    env.update(VEPO_DATA_DIR=str(root / "events"), VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_TRACE_LOG="", VEPO_LEASE_AUTOSAVE_SECS="0",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, payload=None, bindings=None, cwd=repo):
        return subprocess.run(args, cwd=cwd, env=env | (bindings or {}), input=payload,
                              capture_output=True, text=True, check=True, timeout=30)

    def head():
        receipt = run(binary, "op", "log", "--ref", "second", "-l", "1", "--json")
        return json.loads(receipt.stdout)[0]["new_delta_id"]

    run("git", "init", "-q", "-b", "main")
    (repo / "tracked.txt").write_text("base\n")
    run("git", "add", "tracked.txt")
    tree = run("git", "write-tree").stdout.strip()
    commit = run("git", "commit-tree", tree, payload="reused hook fixture\n").stdout.strip()
    run("git", "update-ref", "refs/heads/main", commit)
    run(binary, "init")
    first = json.loads(run(binary, "slot", "create", "first", "--json").stdout)
    run(binary, "slot", "remove", "first")
    second = json.loads(run(binary, "slot", "create", "second", "--json").stdout)
    try:
        path = Path(second["path"])
        assert path == Path(first["path"]), "allocator did not reuse the first physical Slot"
        assert first["env"]["VEPO_LEASE_SOCK"] != second["env"]["VEPO_LEASE_SOCK"]
        assert head() == second["delta_id"]
        text = path / "tracked.txt"
        payload = json.dumps({"hook_event_name": "SessionEnd", "cwd": str(path)})
        alias = root / "old-slot-alias"
        alias.symlink_to(path, target_is_directory=True)
        retired_alias = first["env"] | {"VEPO_SLOT_DIR": str(alias)}
        current_socket_alias = root / "current-socket-alias"
        current_socket_alias.symlink_to(second["env"]["VEPO_LEASE_SOCK"])
        current_alias = second["env"] | {"VEPO_LEASE_SOCK": str(current_socket_alias)}
        expected_to_ignore = bool(int(sys.argv[2]))
        expected_owner_alias = bool(int(sys.argv[3]))
        results = []
        for label, bindings in [("retired", first["env"]), ("retired_alias", retired_alias),
                                ("current", second["env"]), ("current_socket_alias", current_alias), ("path_only", {})]:
            pending = f"{label} native hook case\n"
            text.write_text(pending)
            before = head()
            receipt = run(binary, "slot", "sync", "--from-hook", payload=payload,
                          bindings=bindings, cwd=path)
            after = head()
            assert text.read_text() == pending
            if after != before:
                saved = json.loads(run(binary, "read", after, "tracked.txt", "--json").stdout)
                assert saved["content"] == pending
            results.append({"context": label, "advanced_second_ref": before != after,
                            "quiet": not (receipt.stdout or receipt.stderr)})
        for result in results[:2]:
            assert result["advanced_second_ref"] is not expected_to_ignore, results
            assert result["quiet"] is expected_to_ignore, results
        assert results[2]["advanced_second_ref"] and results[4]["advanced_second_ref"], results
        assert results[3]["advanced_second_ref"] is expected_owner_alias, results
        print(json.dumps({"physical_slot_reused": True, "different_lease_socket": True, "results": results}))
    finally:
        run(binary, "slot", "remove", "second")
