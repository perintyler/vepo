"""Run python3 -IB examples/integration/restart.py /absolute/path/to/vepo."""

import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "store"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1")

    def run(*args):
        return sp.check_output(args, env=env, cwd=repo, timeout=30)

    run("git", "init", "-qb", "main")
    (repo / "item").write_text("base")
    (repo / "vepo.toml").write_text('backend = "auto"\n')
    manifest = repo / "requirements.txt"
    manifest.write_text("# A\n")
    (repo / "package.json").write_text("{}")
    # The projector stamps the used key under a per-repository FNV-1a prefix.
    cache_id = 0xcbf29ce484222325
    for byte in os.fsencode(repo):
        cache_id = (cache_id ^ byte) * 0x100000001b3 & 0xffffffffffffffff
    env["VEPO_DEP_CACHE_DIR"] = str(root / "cache")
    cache = root / "cache" / f"{cache_id:016x}"
    cache.mkdir(parents=True)
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "fixture")
    target = run("git", "rev-parse", "HEAD").decode().strip()
    (repo / ".venv").mkdir()  # Activate Python admission without installing packages.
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

    plan, rule, runs = (root / name for name in ("plan.json", "rule", "runs"))
    rule.write_text("a\n")
    runs.touch()
    checker = 'read -r rule < "$1" && echo "$rule:$2:$(cat item)" >> "$3" && test "$rule" = "$2"'
    checker += ' && test ! -e node_modules/replaced'
    seq = itertools.count(1)

    def call(name, **args):
        request = dict(jsonrpc="2.0", id=next(seq), method="tools/call",
                       params=dict(name=name, arguments=args))
        print(json.dumps(request), file=proc.stdin, flush=True)
        if not select.select([proc.stdout], [], [], 15)[0]:
            raise TimeoutError(name)
        response = json.loads(proc.stdout.readline())
        assert response["id"] == request["id"] and not response["result"].get("isError"), response
        return response["result"]["structuredContent"]

    def check(expected, *, read_first=False):
        if not read_first:
            assert call("vepo_status")["integration"]["candidates"] == []
        read = call("vepo_read", path="item")
        assert read["delta_id"] == saved and read["content"] == "saved", read
        row, = read["integration"]["candidates"]
        assert row["status"] == "pending", row
        row, = call("vepo_status", wait_for_integration=True)["integration"]["candidates"]
        if expected != "unknown":
            assert row["build_inputs"]["profile"] == row["profile"]
        assert row["status"] == expected and row["publication_eligible"] is False, row
        assert row["ids"] == [saved] and row["target"] == target, row
        return row["profile"]

    profiles = []
    for session, arg in enumerate(("a", "a", "b")):
        command = ["/bin/sh", "-c", checker, "check", str(rule), arg, str(runs)]
        plan.write_text(json.dumps(dict(groups=[["author"]], target_ref="refs/heads/main",
                                        command=command, inputs=[str(rule)])))
        with sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=dict(env, VEPO_DELTA="author"),
                      stdin=sp.PIPE, stdout=sp.PIPE, text=True) as proc:
            try:
                profiles.append(check("passed"))
                if session == 0:
                    proc.kill()  # Idle after reporting the first pass.
                else:
                    if session == 1:
                        rule.write_text("b\n")
                        profiles.append(check("failed"))
                    if session == 2:
                        # Host Python manifests matter even when omitted from plan.inputs.
                        manifest.write_text("# B\n")
                        assert check("unknown", read_first=True) != profiles[-1]
                        direct = call("vepo_verify", deltas=["author"], command=command)
                        assert direct["delta_id"] == saved and direct["status"] == "error", direct
                        assert "requirements.txt differs" in direct["reason"], direct
                        assert runs.read_text().splitlines().count("b:b:saved") == 1
                        manifest.write_text("# A\n")
                        assert check("passed") == profiles[-1]

                        # A mutable cache can supply packages even without a host install.
                        stamp, = cache.glob(".*.last-used")
                        modules = cache / stamp.name[1:-len(".last-used")] / "node_modules"
                        modules.mkdir(parents=True)
                        (modules / "replaced").touch()
                        observed = call("vepo_read", path="item")["integration"]
                        assert observed["candidates"] == [] and observed["status"] == "unknown", observed
                        assert "node_modules" in observed["reason"], observed
                        modules.rename(modules.with_name("retired"))
                        assert check("passed") == profiles[-1]
                    proc.stdin.close()
                    assert proc.wait(timeout=15) == 0
            finally:
                if proc.poll() is None:
                    proc.kill()
        authors = json.loads(run(binary, "status", "--json"))["deltas"]
        assert [(d["name"], d["id"]) for d in authors] == [("author", saved)], authors

    assert profiles[0] == profiles[1] and len(set(profiles)) == 3, profiles
    assert runs.read_text().splitlines() == ["a:a:saved", "a:a:saved", "b:a:saved", "b:b:saved", "b:b:saved", "b:b:saved"]
    assert run("git", "rev-parse", "HEAD").decode().strip() == target
    print("Saved author survived interruption. Verified fresh runs after restart, input and argv changes, Python drift and implicit package cache drift.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Assertions required")
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve())
