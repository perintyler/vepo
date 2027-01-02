"""python3 -IB examples/integration/external.py /absolute/path/to/vepo"""

import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile
import time


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, timeout=30, text=True).strip()

    run("git", "init", "-qb", "main")
    for name in ("left", "right", "outside"):
        (repo / name).write_text("base")
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "base")
    target = run("git", "rev-parse", "HEAD")
    run(binary, "init")
    ids = {}

    def save(name, before, after):
        if name not in ids:
            run(binary, "new", name)
            ids[name] = json.loads(run(binary, "read", name, name, "--json"))["delta_id"]
        receipt = json.loads(run(
            binary, "edit", name, name, "--expected-delta-id", ids[name],
            "--replace", before, "--with", after, "--json"))
        assert receipt["target"] == name and receipt["previous_delta_id"] == ids[name], receipt
        assert receipt["ops_count"] > 0 and receipt["submission"] is None, receipt
        assert len(receipt["delta_id"]) == 64 and receipt["delta_id"] != ids[name], receipt
        ids[name] = receipt["delta_id"]

    save("left", "base", "first")
    log = root / "runs"
    log.touch()
    plan = root / "plan.json"
    command = ["/bin/sh", "-ec", """
test "$(cat right)" = ok
test "$(cat outside)" = base
cat left >> "$1"
echo >> "$1"
test "$(cat left)" != broken || { echo 'VEPO_FEEDBACK: repair left' >&2; exit 17; }
""", "check", str(log)]
    plan.write_text(json.dumps(dict(watch_refs=True, groups=[["left"], ["right"]],
                                    target_ref="refs/heads/main", command=command)))
    proc = sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                    stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    numbers = itertools.count(1)

    def call(name, **arguments):
        req = dict(jsonrpc="2.0", id=next(numbers), method="tools/call",
                   params=dict(name=name, arguments=arguments))
        print(json.dumps(req), file=proc.stdin, flush=True)
        if not select.select([proc.stdout], [], [], 30)[0]:
            raise TimeoutError(req)
        response = json.loads(proc.stdout.readline())
        result = response["result"]
        assert response["id"] == req["id"] and not result.get("isError"), response
        if arguments.get("integration_only"):
            assert set(result["structuredContent"]) == {"integration"}, result
            assert result["structuredContent"] == json.loads(result["content"][0]["text"])
            assert "feedback" not in result["structuredContent"]["integration"]
        return result["structuredContent"]["integration"]

    def wait(expected):
        compact = call("vepo_status", wait_for_integration=True, integration_only=True)
        assert compact == call("vepo_status", wait_for_integration=True)
        row, = compact["candidates"]
        assert row["status"] == expected and row["target"] == target, row
        assert row["names"] == ["left", "right"]
        assert row["ids"] == row["pinned_delta_ids"] == [ids["left"], ids["right"]]
        assert row["publication_eligible"] is False
        return row

    try:
        assert not call("vepo_status", wait_for_integration=True, integration_only=True)["candidates"]
        save("right", "base", "ok")
        # No MCP activity. Only a background observation can start this job.
        until = time.monotonic() + 20
        while not log.read_text().endswith("\n"):
            if time.monotonic() >= until:
                raise TimeoutError("external save did not trigger automatic integration")
            time.sleep(0.05)
        initial = wait("passed")
        save("outside", "base", "unrelated")
        assert wait("passed") == initial
        save("left", "first", "broken")
        failed = wait("failed")
        feedback, = call("vepo_read", delta="left", path="left")["feedback"]
        assert feedback["detail"] == "repair left" and feedback["ids"] == failed["ids"]
        save("left", "broken", "fixed")
        wait("passed")
        assert call("vepo_read", delta="left", path="left")["feedback"] == []
        assert log.read_text().splitlines() == ["first", "broken", "fixed"]
    finally:
        proc.stdin.close()
        if proc.wait(timeout=20):
            raise RuntimeError("integration server failed")
    print("Verified external saves, immediate waits, exact feedback and unrelated-ref exclusion.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
