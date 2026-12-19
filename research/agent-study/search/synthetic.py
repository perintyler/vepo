import json
import os
import subprocess as sp
import sys

import setup as s
from search import discover, race
from setup import call, lab, save


def synthetic():
    repo = s.out / "repo"
    repo.mkdir()
    os.chdir(repo)
    s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
    s.env.update(
        VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
        VEPO_DATA_DIR=str(s.out / "store"),
        VEPO_SKELETON_DIR=str(s.out / "slots"),
        GIT_AUTHOR_DATE="2026-12-18T00:00:00Z",
        GIT_COMMITTER_DATE="2026-12-18T00:00:00Z",
    )

    def git(*args):
        return sp.check_output(["git", *args], env=s.env, text=True).strip()

    git("init", "-q")
    for key in "ab":
        (repo / key).write_text("2")
    for key in "cde":
        (repo / key).write_text("0")
    git("add", ".")
    s.base = git(
        "-c",
        "user.name=lab",
        "-c",
        "user.email=lab@invalid",
        "commit-tree",
        git("write-tree"),
        "-m",
        "capacity",
    )
    git("update-ref", "HEAD", s.base)
    call("fixture", "init")

    def pin(name):
        return json.loads(call("fixture", "read", name, "a", "--json").stdout)[
            "delta_id"
        ]

    def edit(name, key, num, parent=None):
        if parent:
            call("fixture", "fork", parent, name)
        else:
            call("fixture", "new", name, "--base", s.base)
        call(
            "fixture",
            "edit",
            name,
            "--batch",
            "-",
            data=json.dumps([dict(path=key, content=str(num))]),
        )
        return pin(name)

    changes = [edit(k, k, 4 if k in "ab" else 1) for k in "abcde"]
    cmd = ["python3", "-IB", str(lab / "capacity.py")]
    info = discover("control", changes[:2], cmd + ["screen"])
    assert info["proof"]["certified"] == [3]
    save(s.out / "control-root.json", info)

    def compose(name, x, y):
        call("fixture", "compose", x, y, "--as", name, "--fail-on-conflict")
        return pin(name)

    bad = compose("over", *changes[:2])
    left = edit("left", "a", 3, bad)
    right = edit("right", "b", 3, bad)
    both = compose("joint", left, right)
    cheat = edit("rollback", "a", 2, bad)
    call(
        "collision",
        "compose",
        left,
        cheat,
        "--as",
        "collision",
        "--fail-on-conflict",
        strict=False,
    )
    conf = call("collision", "conflicts", "collision", "--json", strict=False)
    print("collision", conf.stdout[:160], flush=True)
    save(
        s.out / "fixture.json",
        dict(
            base=s.base,
            changes=changes,
            bad=bad,
            left=left,
            right=right,
            both=both,
            rollback=cheat,
        ),
    )
    results = race(
        "control",
        dict(joint=both, rollback=cheat, left=left, right=right),
        cmd,
        ["capacity", "service_floor"],
    )
    assert all(
        [r["candidate"] for r in a["rows"] if r["verified"]] == ["joint"]
        for a in results
    )
    call("joint", "verify", left, right, "--json", "--", *cmd, "full", strict=False)
    # Exact small search with two independent causes and a masking change.
    multi = ["python3", "-IB", str(lab / "multi.py")]
    report = discover("multi", changes, multi)
    save(s.out / "multi-root.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    synthetic()
