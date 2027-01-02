"""Run python3 -IB examples/integration/owner_crash.py /absolute/path/to/vepo on Unix."""

from contextlib import contextmanager
import itertools
import json
import os
from pathlib import Path
import select
import signal
import socket
import subprocess as sp
import sys
import tempfile


# The original checker would pass if allowed to finish. The shell and child hold fd 3.
# Even the safety timeout writes a failure marker so it cannot fake cleanup.
CHECK = """#!/bin/sh
set -eu
version=A
printf '%s:%s:%s\\n' "$version" "$(cat item)" "$(cat target)" >> "$1/runs"
if test "$version" = A; then
    pwd -P > "$1/tree"
    exec 3>"$1/live"
    "$2" -IB -c '
import os, select, sys
from pathlib import Path
root = Path(sys.argv[1])
gate = os.open(root / "release", os.O_RDONLY | os.O_NONBLOCK)
os.write(3, b"x")
released = select.select([gate], [], [], 90)[0]
(root / "late").write_text("released" if released else "timed out")
    ' "$1"
    echo parent >> "$1/late"
    exit 0
fi
exit 17
"""


def ready(fd, event):
    if not select.select([fd], [], [], 30)[0]:
        raise TimeoutError(event)


def exercise(root, binary, *, selected):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, text=True, timeout=30).strip()

    def advance(label):
        (repo / "target").write_text(label)
        run("git", "add", "item", "target", "vepo.toml")
        run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-qm", label)
        return run("git", "rev-parse", "HEAD")

    run("git", "init", "-qb", "main")
    (repo / "item").write_text("base")
    (repo / "vepo.toml").write_text('backend = "auto"\n')
    base = advance("old")
    run(binary, "init")
    run(binary, "new", "author")
    before = json.loads(run(binary, "read", "author", "item", "--json"))
    receipt = json.loads(run(
        binary, "edit", "author", "item", "--expected-delta-id", before["delta_id"],
        "--replace", "base", "--with", "saved", "--json"))
    assert receipt["target"] == "author" and receipt["previous_delta_id"] == before["delta_id"], receipt
    assert receipt["ops_count"] > 0 and receipt["submission"] is None, receipt
    assert len(receipt["delta_id"]) == 64 and receipt["delta_id"] != before["delta_id"], receipt
    saved = receipt["delta_id"]

    plan, tool, address = (root / name for name in ("plan.json", "check", "mcp.sock"))
    tool.write_text(CHECK)
    tool.chmod(0o700)
    command = [str(tool), str(root), sys.executable]
    config = dict(groups=[["author"]], target_ref="refs/heads/main")
    if selected:
        config.update(trusted_selected=True, selected_compute=dict(steps=[
            dict(name="crash", command=command, cacheable=False)
        ]))
    else:
        config["command"] = command
    plan.write_text(json.dumps(config))

    # A different session can own another job in this repository.
    jobs = repo / ".vepo" / "compute" / "jobs"
    unrelated = jobs / "job-unrelated"
    sentinel = unrelated / "ws" / "sentinel"
    sentinel.parent.mkdir(parents=True)
    sentinel.write_text("untouched")
    original = sentinel.stat()

    @contextmanager
    def owner():
        with sp.Popen([binary, "mcp", "--integrate", plan, "--listen", address],
                      stdin=sp.PIPE, stdout=sp.PIPE, cwd=repo, env=env) as proc:
            try:
                ready(proc.stdout, "owner startup")
                assert os.read(proc.stdout.fileno(), 6) == b"READY\n"
                yield proc
            finally:
                if proc.poll() is None:
                    proc.kill()

    seq = itertools.count(1)

    def call(name, **args):
        request = dict(jsonrpc="2.0", id=next(seq), method="tools/call",
                       params=dict(name=name, arguments=args))
        with socket.socket(socket.AF_UNIX) as peer:
            peer.settimeout(30)
            peer.connect(str(address))
            peer.sendall((json.dumps(request) + "\n").encode())
            with peer.makefile("rb") as stream:
                reply = json.loads(stream.readline())
        assert reply["id"] == request["id"] and not reply["result"].get("isError"), reply
        result = reply["result"]["structuredContent"]
        if name == "vepo_read":
            assert result["content"] == "saved" and result["delta_id"] == saved, result
        row, = result["integration"]["candidates"]
        assert row["ids"] == [saved] and row["publication_eligible"] is False, row
        return row

    live, release = root / "live", root / "release"
    os.mkfifo(live)
    os.mkfifo(release)
    with os.fdopen(os.open(live, os.O_RDONLY | os.O_NONBLOCK), "rb", buffering=0) as life, \
            os.fdopen(os.open(release, os.O_RDWR | os.O_NONBLOCK), "wb", buffering=0) as gate:
        try:
            with live.open("wb") as startup_writer, owner() as first:
                old = call("vepo_read", delta="author", path="item")
                assert old["status"] == "pending" and old["target"] == base, old
                ready(life, "checker descendant startup")
                assert life.read(1) == b"x"
                startup_writer.close()  # Only the checker and its child can now delay EOF.
                tree = Path((root / "tree").read_text().rstrip("\n"))
                assert tree != repo and (tree / "item").read_text() == "saved", tree
                first.kill()
                assert first.wait(timeout=15) == -signal.SIGKILL

            tip = advance("new")
            stat = tool.stat()
            replacement = root / "replacement"
            replacement.write_text(CHECK.replace("version=A", "version=B"))
            replacement.chmod(0o700)
            os.utime(replacement, ns=(stat.st_atime_ns, stat.st_mtime_ns))
            replacement.replace(tool)
            now = tool.stat()
            assert (now.st_size, now.st_mtime_ns) == (stat.st_size, stat.st_mtime_ns)

            with owner() as second:
                fresh = call("vepo_read", delta="author", path="item")
                assert fresh["status"] == "pending" and fresh["target"] == tip, fresh
                assert fresh["profile"] != old["profile"], fresh
                row = call("vepo_status", wait_for_integration=True)
                if selected:
                    assert row["execution"] == "selected" and row["steps"][0]["status"] == "Executed", row
                assert row["status"] == "failed" and row["exit_code"] == 17, row
                assert row["target"] == row["base_oid"] == tip != base, row
                assert row["profile"] == row["build_inputs"]["profile"] == fresh["profile"], row
                assert row["pinned_delta_ids"] == [saved] and row["verified"] is False, row
                ready(life, "abandoned checker or its child did not exit")
                assert life.read(1) == b"", "the check or its descendant survived"
                assert not tree.exists(), tree
                second.stdin.close()
                assert second.wait(timeout=15) == 0
        finally:
            # Unblock stranded children even on assertion failure.
            gate.write(b"go\n")

    assert not (root / "late").exists() and not address.exists()
    assert set(jobs.iterdir()) == {unrelated}, list(jobs.iterdir())
    assert sentinel.stat().st_ino == original.st_ino and sentinel.read_text() == "untouched"
    runs = (root / "runs").read_text().splitlines()
    assert runs == ["A:saved:old", "B:saved:new"], runs
    authors = json.loads(run(binary, "status", "--json"))["deltas"]
    assert [(d["name"], d["id"], d["base_oid"]) for d in authors] == [("author", saved, base)]
    assert run("git", "rev-parse", "HEAD") == tip and (repo / "item").read_text() == "base"
    print(json.dumps(dict(selected=selected, runs=runs, author=saved, abandoned=old, current=row)))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    binary = Path(sys.argv[1]).resolve(strict=True)
    for selected in (False, True):
        with tempfile.TemporaryDirectory() as temp:
            exercise(Path(temp).resolve(), binary, selected=selected)
