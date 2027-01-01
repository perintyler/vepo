"""Run python3 -IB examples/integration/watch.py /absolute/path/to/vepo on Unix."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import select
import signal
import socket
import subprocess as sp
import sys
import tempfile
import time


WATCH_MS = 100
CHECK = """
set -eu
api=$(cat api)
library=$(cat library)
target_marker=original
if test -f target-marker; then
    target_marker=$(cat target-marker)
fi
verifier_input=$(cat "$2")
printf '%s %s %s %s\n' "$api" "$library" "$target_marker" "$verifier_input" >> "$1"
test "$api" = "$library"
"""


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1")

    def run(*args, stdin=None):
        return sp.check_output(args, cwd=repo, env=env, input=stdin, text=True,
                               timeout=30).strip()

    run("git", "init", "-qb", "main")
    names = ("api", "library")
    for name in names:
        (repo / name).write_text("base")
    (repo / "vepo.toml").write_text('backend = "auto"\n')
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "fixture")
    author_base = run("git", "rev-parse", "HEAD")
    target, target_ref = author_base, "refs/heads/integration-target"
    run("git", "update-ref", target_ref, target)
    run(binary, "init")

    ids = {}
    for name in names:
        run(binary, "new", name)
        ids[name] = json.loads(run(binary, "read", name, name, "--json"))["delta_id"]

    def save(name, before, value):
        run(binary, "edit", name, name, "--expected-delta-id", ids[name],
            "--replace", before, "--with", value)
        saved = json.loads(run(binary, "read", name, name, "--json"))
        assert saved["content"] == value and saved["delta_id"] != ids[name], saved
        ids[name] = saved["delta_id"]

    for name in names:
        save(name, "base", "v1")

    plan, log, address, verifier_input = (
        root / name for name in ("plan.json", "runs", "mcp.sock", "verifier-input")
    )
    log.touch()
    verifier_input.write_text("initial")
    plan.write_text(json.dumps(dict(
        groups=[[name] for name in names], target_ref=target_ref, watch_ms=WATCH_MS,
        command=["/bin/sh", "-c", CHECK, "check", str(log), str(verifier_input)],
        inputs=[str(verifier_input)],
    )))

    @contextmanager
    def owner():
        with sp.Popen([binary, "mcp", "--integrate", plan, "--listen", address],
                      stdin=sp.PIPE, stdout=sp.PIPE, bufsize=0, cwd=repo, env=env) as proc:
            try:
                if not select.select([proc.stdout], [], [], 30)[0]:
                    raise TimeoutError("integration owner did not become ready")
                assert proc.stdout.readline() == b"READY\n"
                yield proc
            finally:
                if proc.poll() is None:
                    proc.kill()

    def check_runs(expected):
        # Wait for evidence from the checker before sending any MCP request.
        deadline = time.monotonic() + 30
        while True:
            actual = log.read_text().splitlines()
            assert actual == expected[:len(actual)], actual
            if actual == expected:
                return
            if time.monotonic() >= deadline:
                raise TimeoutError(f"checker ran {actual!r}; expected {expected!r}")
            time.sleep(0.02)

    def verify(status, exit_code):
        request = dict(jsonrpc="2.0", id=1, method="tools/call",
                       params=dict(name="vepo_status", arguments=dict(wait_for_integration=True)))
        with socket.socket(socket.AF_UNIX) as peer:
            peer.settimeout(30)
            peer.connect(str(address))
            peer.sendall((json.dumps(request) + "\n").encode())
            with peer.makefile("rb") as stream:
                reply = json.loads(stream.readline())
        assert reply["id"] == request["id"] and not reply["result"].get("isError"), reply
        integration = reply["result"]["structuredContent"]["integration"]
        assert integration["watch_ms"] == WATCH_MS
        assert integration["groups"] == [
            [dict(name=name, delta_id=ids[name], state="saved")] for name in names
        ], integration
        row, = integration["candidates"]
        pins = [ids[name] for name in names]
        assert row["names"] == list(names), row
        assert row["ids"] == row["pinned_delta_ids"] == pins, row
        assert row["build_inputs"]["pinned_delta_ids"] == pins, row
        assert row["target"] == row["base_oid"] == target, row
        assert row["status"] == status and row["exit_code"] == exit_code, row
        assert row["verified"] is (status == "passed"), row
        assert row["publication_eligible"] is False, row
        return row

    def idle(expected):
        # Leave several watch intervals with no requests before checking for duplicates.
        time.sleep(WATCH_MS * 10 / 1000)
        check_runs(expected)

    expected = ["v1 v1 original initial"]
    with owner() as first:
        check_runs(expected)
        verify("passed", 0)
        idle(expected)

        stale_api_id = ids["api"]
        save("api", "v1", "v2")
        expected.append("v2 v1 original initial")
        check_runs(expected)
        verify("failed", 1)

        save("library", "v1", "v2")
        expected.append("v2 v2 original initial")
        check_runs(expected)
        repaired = verify("passed", 0)

        stale = sp.run([binary, "edit", "api", "api", "--expected-delta-id", stale_api_id,
                        "--replace", "v2", "--with", "stale"], cwd=repo, env=env,
                       capture_output=True, text=True, timeout=30)
        assert stale.returncode != 0 and "STALE_READ" in stale.stderr, stale
        saved_api = json.loads(run(binary, "read", "api", "api", "--json"))
        assert saved_api["delta_id"] == ids["api"] and saved_api["content"] == "v2", saved_api
        idle(expected)

        first.kill()
        assert first.wait(timeout=15) == -signal.SIGKILL

    with owner() as second:
        expected.append("v2 v2 original initial")
        check_runs(expected)
        assert verify("passed", 0)["profile"] == repaired["profile"]

        marker = run("git", "hash-object", "-w", "--stdin", stdin="advanced")
        entries = run("git", "ls-tree", author_base)
        tree = run("git", "mktree", stdin=f"{entries}\n100644 blob {marker}\ttarget-marker\n")
        target = run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                     "commit-tree", tree, "-p", author_base, "-m", "advance integration target")
        run("git", "update-ref", target_ref, target, author_base)
        expected.append("v2 v2 advanced initial")
        check_runs(expected)
        advanced = verify("passed", 0)

        replacement = root / "next-verifier-input"
        replacement.write_text("updated")
        replacement.replace(verifier_input)
        expected.append("v2 v2 advanced updated")
        check_runs(expected)
        assert verify("passed", 0)["profile"] != advanced["profile"]
        idle(expected)
        second.stdin.close()
        assert second.wait(timeout=15) == 0

    check_runs(expected)
    assert not address.exists()
    authors = json.loads(run(binary, "status", "--json"))["deltas"]
    assert {d["name"]: d["id"] for d in authors} == ids, authors
    assert all(d["base_oid"] == author_base for d in authors), authors
    assert run("git", "rev-parse", "HEAD") == author_base
    assert run("git", "rev-parse", target_ref) == target
    assert not run("git", "status", "--porcelain", "--untracked-files=no")
    print(json.dumps(dict(runs=expected, ids=ids)))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
