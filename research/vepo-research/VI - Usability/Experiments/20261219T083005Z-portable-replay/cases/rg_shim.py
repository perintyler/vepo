"""Replay an explicit outside-Slot rg bypass with the shim enabled and disabled."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

vepo, real_rg = (Path(arg).resolve(strict=True) for arg in sys.argv[1:])
with tempfile.TemporaryDirectory(prefix="vfr-rg-portability-") as directory:
    root = Path(directory).resolve()
    repo = root / "repo"
    outside = root / "outside"
    repo.mkdir()
    outside.mkdir()
    env = {key: value for key, value in os.environ.items() if not key.startswith("VEPO_")}
    env.pop("RIPGREP_CONFIG_PATH", None)
    env.update(VEPO_DATA_DIR=str(root / "events"),
               VEPO_SKELETON_DIR=str(root / "slots"),
               VEPO_LEASE_AUTOSAVE_SECS="0",
               VEPO_REAL_RG=str(real_rg),
               VEPO_TRACE_LOG="",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.test",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.test")

    def run(*args, cwd=repo, env_override=None, payload=None):
        return subprocess.run(args, cwd=cwd, env=env if env_override is None else env_override,
                              text=True, capture_output=True, input=payload, timeout=30,
                              check=True).stdout.strip()

    def bypass_count():
        events = (root / "events" / "events").glob("*.jsonl")
        rows = (json.loads(line) for path in events for line in path.read_text().splitlines())
        return sum(row.get("kind") == "slot_bypass" and row.get("surface") == "rg_shim"
                   for row in rows)

    run("git", "init", "-q", "-b", "main")
    tree = run("git", "write-tree")
    base = run("git", "commit-tree", tree, payload="rg attribution fixture\n")
    run("git", "update-ref", "refs/heads/main", base)
    lease = json.loads(run(vepo, "slot", "create", "rg-fixture", "--json"))
    try:
        (outside / "expected.txt").write_text("fixture\n")
        shim = root / "rg"
        shim.symlink_to(vepo)
        shim_env = {**env, **lease["env"]}
        counts = [bypass_count()]
        for command, override in [(real_rg, shim_env),
                                  (shim, {**shim_env, "VEPO_NO_RG_SHIM": "1"}),
                                  (shim, shim_env)]:
            result = run(command, "--files", cwd=outside, env_override=override)
            assert result == "expected.txt", result
            counts.append(bypass_count())
        increments = [after - before for before, after in zip(counts, counts[1:])]
        assert increments == [0, 0, 1], increments
        print(json.dumps({"native_rg_bypasses": increments[0],
                          "disabled_shim_bypasses": increments[1],
                          "enabled_shim_bypasses": increments[2],
                          "verified_files": 1}))
    finally:
        run(vepo, "slot", "remove", "rg-fixture")
