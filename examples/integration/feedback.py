"""python3 -IB examples/integration/feedback.py /absolute/path/to/vepo"""

import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile


CHECK = r"""
test "$(cat lib)" = shared
echo 'unmarked-private' >&2
echo 'VEPO_FEEDBACK: stdout-private'
case "$(cat task)" in
    broken) printf '%s\n' 'VEPO_FEEDBACK: broken: invalid argument' >&2; exit 17 ;;
    noisy) printf '%s\n' "VEPO_FEEDBACK: $1" >&2; exit 18 ;;
    silent) exit 21 ;;
    stable|fixed) exit 0 ;;
    *) exit 19 ;;
esac
"""


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1",
               GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid")

    def run(*args, data=""):
        return sp.check_output(args, input=data, cwd=repo, env=env, timeout=30, text=True).strip()

    run("git", "init", "-qb", "main")
    target = run("git", "commit-tree", run("git", "write-tree"), "-m", "fixture")
    run("git", "update-ref", "refs/heads/main", target)
    run(binary, "init")
    tasks = {"author": "broken", "other": "noisy", "quiet": "silent", "stable": "stable"}
    for name, data in {**tasks, "lib": "shared"}.items():
        run(binary, "new", name)
        run(binary, "edit", name, "lib" if name == "lib" else "task", "--expected-digest", "<missing>", "--stdin", data=data)
    ids = {r["name"]: r["id"] for r in json.loads(run(binary, "status", "--json"))["deltas"]}
    plan = root / "plan.json"
    plan.write_text(json.dumps(dict(target_ref="refs/heads/main", groups=[list(tasks), ["lib"]],
                                    command=["/bin/sh", "-ec", CHECK, "check", "noisy: λΔ " * 512])))
    proc = sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                    stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    numbers = itertools.count(1)

    def call(name, **arguments):
        req = dict(jsonrpc="2.0", id=next(numbers), method="tools/call",
                   params=dict(name=name, arguments=arguments))
        print(json.dumps(req), file=proc.stdin, flush=True)
        if not select.select([proc.stdout], [], [], 60)[0]:
            raise TimeoutError(req)
        response = json.loads(proc.stdout.readline())
        result = response["result"]
        assert response["id"] == req["id"] and not result.get("isError"), response
        body = result["structuredContent"]
        info = body["integration"]
        assert info["publication_eligible"] is False
        assert "unmarked-private" not in json.dumps(result) and "stdout-private" not in json.dumps(result)
        assert all("detail" not in row for row in info["candidates"])
        assert json.loads(result["content"][0]["text"])["integration"] == info
        return body

    def verify():
        # One synchronization per batch. Feedback itself must come from reads.
        rows = call("vepo_status", wait_for_integration=True)["integration"]["candidates"]
        assert len(rows) == len(tasks) == len({r["delta_id"] for r in rows})
        failures = {}
        for row, (name, task) in zip(rows, tasks.items()):
            assert row["names"] == [name, "lib"] and row["target"] == target
            assert row["ids"] == row["pinned_delta_ids"] == [ids[name], ids["lib"]]
            assert row["profile"] and row["publication_eligible"] is False
            code = {"broken": 17, "noisy": 18, "silent": 21}.get(task, 0)
            assert row["exit_code"] == code and row["status"] == ("failed" if code else "passed")
            if code:
                failures[name] = row
        for author in [*tasks, "lib"]:
            body = call("vepo_read", delta=author, path="lib" if author == "lib" else "task")
            assert body["delta_id"] == ids[author] and body["content"] == tasks.get(author, "shared")
            actual = body["integration"]["feedback"]
            expected = {n for n in failures if author in (n, "lib")}
            assert len(actual) == len(expected) and {f["names"][0] for f in actual} == expected
            for item in actual:
                name = item["names"][0]
                for field in ("names", "ids", "target", "profile", "delta_id", "build_id", "status"):
                    assert item[field] == failures[name][field], item
                assert item["publication_eligible"] is False
                assert 0 < len(item["detail"].encode()) <= 1024
                marker = {"author": "broken: invalid argument", "other": "noisy:", "quiet": "21"}
                assert marker[name] in item["detail"], item
        return rows

    try:
        call("vepo_read", delta="lib", path="lib")
        before = verify()
        edit = call("vepo_edit", delta="author", path="task", content="fixed",
                    expected_delta_id=ids["author"])
        assert edit["parent_delta_id"] == ids["author"] != edit["delta_id"]
        assert edit["integration"]["feedback"] == []
        ids["author"], tasks["author"] = edit["delta_id"], "fixed"
        after = verify()
        assert after[0]["delta_id"] != before[0]["delta_id"] and after[1:] == before[1:]
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except sp.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
    assert proc.returncode == 0
    print("Verified exact failure feedback, bounded stderr, sibling exclusion and replacement.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
