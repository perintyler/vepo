"""Exercise the native release hook on a reused physical Slot in a private repository."""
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
        receipt = run(binary, "op", "log", "--ref", "first", "-l", "1", "--json")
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
    second = json.loads(run(binary, "slot", "create", "first", "--json").stdout)
    try:
        path = Path(second["path"])
        assert path == Path(first["path"]), "allocator did not reuse the first physical Slot"
        assert first["env"]["VEPO_LEASE_SOCK"] == second["env"]["VEPO_LEASE_SOCK"]
        assert first["pid"] != second["pid"]
        assert head() == second["delta_id"]
        text = path / "tracked.txt"
        action, target_style = sys.argv[4:6]
        event_target = str(path) if target_style == "path" else "first"
        payload = json.dumps(
            {"hook_event_name": "WorktreeRemove", "worktree_path": event_target}
            if action == "remove" else {"hook_event_name": "SessionEnd", "cwd": event_target}
        )
        context = sys.argv[2]
        alias = root / "retired-checkout-alias"
        alias.symlink_to(path, target_is_directory=True)
        bindings = {"retired": first["env"],
                    "retired_alias": first["env"] | {"VEPO_SLOT_DIR": str(alias)},
                    "current": second["env"],
                    "missing_slot": {k: v for k, v in first["env"].items() if k != "VEPO_SLOT_DIR"},
                    "missing_socket": {k: v for k, v in first["env"].items() if k != "VEPO_LEASE_SOCK"},
                    "current_without_slot": {k: v for k, v in second["env"].items() if k != "VEPO_SLOT_DIR"},
                    "current_without_socket": {k: v for k, v in second["env"].items() if k != "VEPO_LEASE_SOCK"},
                    "session_only": {"VEPO_SLOT_SESSION": first["env"]["VEPO_SLOT_SESSION"]},
                    "path_only": {}}[context]
        generations = [meta["env"].get("VEPO_SLOT_SESSION") for meta in [first, second]]
        if sys.argv[3] == "1":
            assert all(generations) and generations[0] != generations[1]
        pending = "replacement edit pending\n"
        text.write_text(pending)
        before = head()
        options = ["first"] if target_style == "explicit" else ["--from-hook"]
        receipt = run(binary, "slot", action, *options, payload=payload,
                      bindings=bindings, cwd=path)
        after = head()
        active = json.loads(run(binary, "slot", "ls", "--json").stdout)
        still_active = any(item["delta"] == "first" for item in active)
        if after != before:
            saved = json.loads(run(binary, "read", after, "tracked.txt", "--json").stdout)
            assert saved["content"] == pending
        if still_active:
            assert text.read_text() == pending
        print(json.dumps({"context": context, "same_delta": True, "same_socket": True, "has_distinct_generations": all(generations) and generations[0] != generations[1], "action": action, "target_style": target_style,
                          "different_lease_pids": True, "advanced_second_ref": after != before,
                          "replacement_still_active": still_active,
                          "quiet": not (receipt.stdout or receipt.stderr)}))
    finally:
        active = json.loads(run(binary, "slot", "ls", "--json").stdout)
        if any(item["delta"] == "first" for item in active):
            run(binary, "slot", "remove", "first")
