"""Run python3 -IB examples/integration/motion.py /absolute/path/to/vepo [--virtual | --fixed]."""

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
if test "$1" = motion; then
    mkdir motion
    dep=virtual
else
    dep="$(cat "$1/dep")"
fi
pair="$(cat task)-$(cat lib)-$(cat version)-$dep"
echo "$pair" >> "$1/runs"
case "$pair" in
    one-util-base-A|one-util-base-virtual) gate=old ;;
    stale-util-next-A|stale-util-next-virtual) gate=late ;;
    three-util-next-A|three-util-next-virtual) gate=new ;;
    fixed-util-next-virtual) gate=fixed ;;
    three-util-next-B|two-util-base-A|two-util-base-B) exit 0 ;;
    *) exit 2 ;;
esac
touch "$1/$gate"
i=0
until test -e "$1/$gate.go"; do
    i=$((i+1)); test "$i" -lt 600; sleep 0.1
done
if test "$gate" = late; then
    echo 'VEPO_FEEDBACK: obsolete failure' >&2
    exit 19
fi
test "$gate" = old || test "$gate" = fixed
"""


def exercise(root, binary, virtual=False, fixed=False):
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
    command = ["/bin/sh", "-ec", CHECK, "test", "motion" if virtual else str(root)]
    config = dict(groups=[["task"], ["lib"]], target_ref=target, inputs=[str(dep)])
    if virtual:
        # A gate deliberately involves an outside observer. Never reuse this step.
        step = dict(name="motion", command=command, outputs=["motion"], cacheable=False)
        config["virtual_compute"] = dict(steps=[step])
    else:
        config["command"] = command
    if fixed:
        del config["target_ref"]
        run("git", "tag", "-a", "annotated", "-m", "test", base)
        for bad in (run("git", "rev-parse", "annotated"), run("git", "rev-parse", "HEAD^{tree}"),
                    run("git", "rev-parse", "HEAD:lib"), "f" * len(base)):
            plan.write_text(json.dumps(dict(config, target_oid=bad)))
            result = sp.run([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                            input="", capture_output=True, text=True, timeout=15)
            assert result.returncode > 0 and bad in result.stderr, result
        config["target_oid"] = base
    plan.write_text(json.dumps(config))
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
        assert "obsolete failure" not in json.dumps(result), result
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
        expected = base if fixed else tip
        if fixed:
            assert info["target_ref"] is None and info["target_oid"] == base, info
        assert row["target"] == expected and row["publication_eligible"] is False, row
        if row["status"] in ("passed", "failed"):
            assert row["pinned_delta_ids"] == row["ids"] and row["base_oid"] == expected, row
            if virtual:
                assert row["execution"] == "virtual" and row["steps"][0]["status"] == "Executed", row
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

    # Observe the command's scratch through its actual FUSE mount. No host
    # file access by the sandbox or instrumentation in Vepo is required.
    runs = []
    gates = {}

    def scratch():
        if not virtual:
            yield root
            return
        for line in Path("/proc/self/mountinfo").read_text().splitlines():
            fields, fs = line.split(" - ", 1)
            mount = Path(fields.split()[4].replace(r"\040", " "))
            if fs.startswith("fuse") and mount.is_relative_to(root):
                yield mount / "motion"

    def release(gate):
        (gates.pop(gate) / f"{gate}.go").touch()

    def held(gate):
        for _ in range(400):
            for directory in scratch():
                if not (directory / gate).exists():
                    continue
                gates[gate] = directory
                runs.append((directory / "runs").read_text().splitlines()[-1])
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
        if fixed:
            # The live branch and diagnostic target are now different commits.
            assert call("vepo_status", target_ref=target) == old
            release("old")
            passed = receive(running)
            assert passed["status"] == "passed"
            assert call("vepo_status", wait_for_integration=True, integration_only=True) == passed
            assert edit("task", "two")["status"] == "pending"
            changed = wait("passed")
            assert changed["ids"] != passed["ids"]
            dep.write_text("B")
            assert status() is None
            assert read()["profile"] != changed["profile"]
            wait("passed")
            assert (root / "runs").read_text().splitlines() == [
                "one-util-base-A", "two-util-base-A", "two-util-base-B"]
            print("Verified fixed commit, invalid objects, branch drift and author/input refresh.")
            return
        assert status() is None and receive(running) is None

        # Reverse the order. A new wait must notice a target move on its
        # own, with no second request and the original checker still gated.
        assert read()["status"] == "pending"
        tip = advance(tip)
        assert call("vepo_status", target_ref=target, wait_for_integration=True) is None
        assert runs == ["one-util-base-virtual" if virtual else "one-util-base-A"]

        # Supersede a queued revision, too. Both waits must return before the
        # old command exits. The second must describe the replacement batch.
        middle = edit("task", "two")
        assert middle["status"] == "pending"
        queued = barrier(middle)
        stale = edit("task", "stale")
        assert stale["status"] == "pending" and receive(queued) == stale
        release("old")
        # The worker cannot enter the next command until it has handled the old green.
        assert held("late") == stale
        waiting = barrier(stale)
        newest = edit("task", "three")
        assert newest["status"] == "pending" and receive(waiting) == newest
        assert read() == read() == newest
        release("late")
        # The superseded failure and its diagnostic must stay detached.
        assert held("new") == newest
        current = barrier(newest)
        release("new")
        failed = receive(current)
        assert failed["status"] == "failed" and read() == failed

        stat = dep.stat()
        dep.write_text("B")
        os.utime(dep, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        assert status() is None
        if virtual:
            repaired = edit("task", "fixed")
            assert held("fixed") == repaired
            release("fixed")
        assert read()["profile"] != failed["profile"]
        passed = wait("passed")
        assert read() == passed

        tip = advance(tip, task="incompatible")
        assert status() is None
        read()
        assert wait("conflict")["paths"] == ["task"]
        tip = advance(tip, task="fixed" if virtual else "three", lib="util")
        assert status() is None
        read()
        assert wait("integrated") == read()
    finally:
        for gate in list(gates):
            release(gate)
        proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except sp.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
    assert proc.returncode == 0
    if virtual:
        assert runs == ["one-util-base-virtual", "stale-util-next-virtual",
                        "three-util-next-virtual", "fixed-util-next-virtual"], runs
    else:
        runs = (root / "runs").read_text().splitlines()
        assert runs == ["one-util-base-A", "stale-util-next-A", "three-util-next-A", "three-util-next-B"], runs
    rows = json.loads(run(binary, "status", "--json"))["deltas"]
    assert {d["name"]: d["id"] for d in rows} == ids and all(d["base_oid"] == base for d in rows)
    assert run("git", "rev-parse", "HEAD") == base and run("git", "rev-parse", target) == tip
    assert not run("git", "status", "--porcelain", "--untracked-files=no")
    print("Verified concurrent waits, target moves before and after wait, supersession, late pass and failure suppression, coalescing, dependency drift, conflict and integration.", runs)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) < 2 or sys.argv[2:] not in ([], ["--virtual"], ["--fixed"]) or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True), "--virtual" in sys.argv, "--fixed" in sys.argv)
