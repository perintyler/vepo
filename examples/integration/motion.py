"""Run python3 -IB examples/integration/motion.py /absolute/path/to/vepo."""

import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile
import time


# Every execution records its actual private tree and dependency before blocking.
CHECK = """
pair="$(cat task)-$(cat lib)-$(cat version)-$(cat "$1/dep")"
echo "$pair" >> "$1/runs"
case "$pair" in
    one-util-base-A) gate=old ;;
    three-util-next-A) gate=new ;;
    three-util-next-B) exit 0 ;;
    *) exit 2 ;;
esac
touch "$1/$gate"
i=0
until test -e "$1/$gate.go"; do
    i=$((i+1)); test "$i" -lt 600; sleep 0.1
done
test "$gate" = old
"""


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1", GIT_AUTHOR_NAME="Test",
               GIT_COMMITTER_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid",
               GIT_COMMITTER_EMAIL="test@example.invalid")

    def run(*args, data=""):
        return sp.check_output(args, cwd=repo, env=env, input=data, text=True, timeout=30).strip()

    target = "refs/remotes/origin/main"

    def advance(parent="", task="base", lib="base", version="next"):
        entries = []
        for path, text in (("lib", lib), ("task", task), ("version", version)):
            blob = run("git", "hash-object", "-w", "--stdin", data=text)
            entries.append(f"100644 blob {blob}\t{path}\n")
        tree = run("git", "mktree", data="".join(entries))
        parents = ("-p", parent) if parent else ()
        tip = run("git", "commit-tree", tree, *parents, "-m", "fixture")
        run("git", "update-ref", target, tip, parent)
        return tip

    run("git", "init", "-qb", "main")
    base = advance(version="base")
    run("git", "update-ref", "refs/heads/main", base)
    run("git", "read-tree", "-m", "-u", base)
    run(binary, "init")
    for author in ("task", "lib"):
        run(binary, "new", author)
    ids = {r["name"]: r["id"] for r in json.loads(run(binary, "status", "--json"))["deltas"]}
    dep = root / "dep"
    dep.write_text("A")
    plan = root / "plan.json"
    plan.write_text(json.dumps(dict(groups=[["task"], ["lib"]], target_ref=target,
                                    command=["/bin/sh", "-ec", CHECK, "test", str(root)],
                                    inputs=[str(dep)])))
    proc = sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                    stdin=sp.PIPE, stdout=sp.PIPE, bufsize=0)
    seq = itertools.count(1)

    # A superseding edit and the waiter it releases may reply in either order.
    # Unbuffered pipes keep a second ready line visible to select.
    replies = {}

    def send(tool, **args):
        req = dict(jsonrpc="2.0", id=next(seq), method="tools/call",
                   params=dict(name=tool, arguments=args))
        proc.stdin.write((json.dumps(req) + "\n").encode())
        return req

    def receive(req):
        while req["id"] not in replies:
            if not select.select([proc.stdout], [], [], 15)[0]:
                raise TimeoutError(req)
            reply = json.loads(proc.stdout.readline())
            assert not reply["result"].get("isError"), reply
            replies[reply["id"]] = reply["result"]
        result = replies.pop(req["id"])
        tool, args = req["params"]["name"], req["params"]["arguments"]
        body = result["structuredContent"]
        info = body["integration"]
        assert json.loads(result["content"][0]["text"])["integration"] == info
        assert info["publication_eligible"] is False
        if args.get("target_ref") == target:
            assert body["target_oid"] == tip, body
        if tool == "vepo_edit":
            name = args["delta"]
            assert body["parent_delta_id"] == ids[name] != body["delta_id"]
            ids[name] = body["delta_id"]
        if not info["candidates"]:
            if tool == "vepo_status":
                assert "reason" not in info, info
            else:
                assert tool == "vepo_edit" and args["delta"] == "lib", info
                assert "reason" not in info or info["status"] == "unknown", info
            return None
        row, = info["candidates"]
        assert row["names"] == ["task", "lib"] and row["ids"] == [ids["task"], ids["lib"]], row
        assert row["target"] == tip and row["publication_eligible"] is False, row
        return row

    def call(tool, **args):
        return receive(send(tool, **args))

    def edit(name, data):
        return call("vepo_edit", delta=name, path=name, content=data, expected_delta_id=ids[name])

    def read():
        return call("vepo_read", delta="task", path="task")

    def status():
        return call("vepo_status")

    def barrier(pending):
        waiter = send("vepo_status", wait_for_integration=True)
        # This later read must finish on the same connection before the waiter.
        assert read() == pending and waiter["id"] not in replies
        return waiter

    def wait(expected):
        row = call("vepo_status", wait_for_integration=True)
        assert row["status"] == expected, row
        return row

    def held(gate):
        for _ in range(400):
            if (root / gate).exists():
                row = status()
                assert row["status"] == "pending", row
                return row
            time.sleep(0.05)
        raise TimeoutError((gate, status()))

    tip = base
    try:
        assert edit("lib", "util") is None
        old = edit("task", "one")
        assert held("old") == old
        running = barrier(old)
        tip = advance(tip)
        assert status() is None and receive(running) is None

        # Reverse the order. A new wait must notice a target move on its
        # own, with no second request and the original checker still gated.
        assert read()["status"] == "pending"
        tip = advance(tip)
        assert call("vepo_status", target_ref=target, wait_for_integration=True) is None
        assert (root / "runs").read_text().splitlines() == ["one-util-base-A"]

        # Supersede a queued revision, too. Both waits must return before the
        # old command exits. The second must describe the replacement batch.
        middle = edit("task", "two")
        assert middle["status"] == "pending"
        queued = barrier(middle)
        newest = edit("task", "three")
        assert newest["status"] == "pending" and receive(queued) == newest
        assert read() == read() == newest
        (root / "old.go").touch()
        # The worker cannot enter the next command until it has handled the old green.
        assert held("new") == newest
        current = barrier(newest)
        (root / "new.go").touch()
        failed = receive(current)
        assert failed["status"] == "failed" and read() == failed

        stat = dep.stat()
        dep.write_text("B")
        os.utime(dep, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        assert status() is None
        assert read()["profile"] != failed["profile"]
        passed = wait("passed")
        assert read() == passed

        tip = advance(tip, task="incompatible")
        assert status() is None
        read()
        assert wait("conflict")["paths"] == ["task"]
        tip = advance(tip, task="three", lib="util")
        assert status() is None
        read()
        assert wait("integrated") == read()
    finally:
        for gate in ("old.go", "new.go"):
            (root / gate).touch()
        proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except sp.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
    assert proc.returncode == 0
    runs = (root / "runs").read_text().splitlines()
    assert runs == ["one-util-base-A", "three-util-next-A", "three-util-next-B"], runs
    rows = json.loads(run(binary, "status", "--json"))["deltas"]
    assert {d["name"]: d["id"] for d in rows} == ids and all(d["base_oid"] == base for d in rows)
    assert run("git", "rev-parse", "HEAD") == base and run("git", "rev-parse", target) == tip
    assert not run("git", "status", "--porcelain", "--untracked-files=no")
    print("Verified concurrent waits, target moves before and after wait, supersession, late green suppression, coalescing, dependency drift, conflict and integration.", runs)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
