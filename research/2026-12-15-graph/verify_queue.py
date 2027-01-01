"""Replay the reviewed six-change fixture through the integrated queue command."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "archive/scripts"))
from queue_cases import prepare

vepo = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory() as home:
    root = Path(home).resolve()
    repo = root / "repo"
    repo.mkdir()
    edits = prepare(repo, None, "fixture6")
    env = {
        "HOME": str(root),
        "PATH": os.environ["PATH"],
        "TMPDIR": str(root),
        "GIT_CONFIG_NOSYSTEM": "1",
        "VEPO_EVENTS": "off",
        "VEPO_SKELETON_DIR": str(root / "pool"),
        "VEPO_CACHE_DIR": str(root / "cache"),
        "VEPO_INDEX_DIR": str(root / "index"),
    }

    def run(*args, rc=0, text=None):
        proc = subprocess.run(
            args,
            cwd=repo,
            env=env,
            input=text,
            text=True,
            capture_output=True,
            check=False,
            timeout=90,
        )
        if proc.returncode != rc:
            raise RuntimeError(
                (args, proc.returncode, proc.stderr[-600:], proc.stdout[-600:])
            )
        return proc.stdout

    run("git", "init", "-q")
    run("git", "add", ".")
    run(
        "git",
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "-qm",
        "fixture",
    )
    run(vepo, "init")
    for key, (path, text) in edits.items():
        run(vepo, "new", key)
        run(vepo, "edit", key, path, "--stdin", text=text)

    def pins():
        status = json.loads(run(vepo, "status", "--json"))
        return status["head"], {row["name"]: row["id"] for row in status["deltas"]}

    def queue(*args):
        return json.loads(
            run(
                vepo,
                "queue",
                "--strict",
                "--json",
                *edits,
                *args,
                "--",
                sys.executable,
                "-B",
                "check.py",
                rc=3,
            )
        )

    before = pins()
    original = queue()
    assert original["accepted"] == list("AB") and original["landed_oid"] is None
    for budget, expected in [(5, None), (17, None), (18, list("PCAB"))]:
        report = queue("--rescue", "--max-checks", str(budget))
        suggestion = report.pop("rescue")
        assert report == original and pins() == before
        assert suggestion["proposal"] == expected and suggestion["attempts"] <= budget
        assert suggestion["pins"] == before[1]
        print(
            "budget",
            budget,
            "attempts",
            suggestion["attempts"],
            "result",
            suggestion["status"],
            "proposal",
            suggestion["proposal"],
        )
    run(vepo, "new", before[1]["C"])
    shadow = pins()
    assert len(shadow[1]) == len(before[1]) + 1
    err = subprocess.run(
        [vepo, "queue", "--rescue", "--json", *edits, "--", "true"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert err.returncode != 0 and "pinned IDs" in err.stderr and pins() == shadow, err
    print("shadowed ID refused and refs preserved")
