"""Run with python3 -IB examples/integration/oracle.py /absolute/path/to/vepo."""

import fcntl
import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile


GROUPS = [["oak", "ash"], ["red", "blue"]]
PAIRS = list(itertools.product(*GROUPS))
FAIL = ("ash", "blue")
CONFIG = b'backend = "auto"\n'
COMPOSE = "docker-compose.yml"


def tree(left, right):
    compose = f'services:\n  db:\n    image: postgres:{left}\n    ports:\n      - "5432:5432"\n'
    return {"left": (left.encode(), False), "right": (right.encode(), False),
            COMPOSE: (compose.encode(), False), "wrangler.toml": (b'[dev]\nport = 8787\n', False),
            "tool": (b"#!/bin/sh\nexit 0\n", True), "vepo.toml": (CONFIG, False)}


def check():
    # Record every invocation, including invalid trees and the deliberate failure.
    files = {p.name: (p.read_bytes(), bool(p.stat().st_mode & 0o111))
             for p in Path.cwd().iterdir() if p.name not in (".git", ".vepo")}
    expected = {p: tree(*p) for p in PAIRS}
    for right in GROUPS[1]:
        expected["oak", right, "edited"] = tree("oak", right) | {"note": (b"oak only", False)}
    pair = next((p for p, contents in expected.items() if contents == files), None)
    with Path(__file__).with_name("runs").open("a") as log:
        print(json.dumps(pair if pair else repr(files)), file=log)
    # Inspect the file Compose would select, without invoking Docker.
    selected = Path(os.environ.get("COMPOSE_FILE", COMPOSE).split(os.pathsep)[0])
    overrides = ("COMPOSE_FILE", "VEPO_WRANGLER_PORT", "WRANGLER_DEV_PORT", "INSPECTOR_PORT")
    with Path(__file__).with_name("ports").open("a") as log:
        print(json.dumps([int(os.environ["VEPO_SLOT"]), selected.read_text(),
                          Path(COMPOSE).read_text(), sorted(set(overrides) & os.environ.keys())]), file=log)
    return 2 if pair is None else int(pair == FAIL)


def exercise(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, timeout=30)

    run("git", "init", "-qb", "main")
    for path, (data, executable) in tree("base", "base").items():
        (repo / path).write_bytes(data)
        (repo / path).chmod(0o755 if executable else 0o644)
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "fixture")
    target = run("git", "rev-parse", "HEAD").decode().strip()
    run(binary, "init")
    ids = {}
    for group, path in zip(GROUPS, ["left", "right"]):
        for name in group:
            run(binary, "new", name)
            before = json.loads(run(binary, "read", name, path, "--json"))
            assert before["content"] == "base" and before["executable"] is False, before
            run(binary, "edit", name, path, "--expected-delta-id", before["delta_id"],
                "--replace", "base", "--with", name)
            saved = json.loads(run(binary, "read", name, path, "--json"))
            assert saved["content"] == name and saved["executable"] is False, saved
            assert saved["delta_id"] != before["delta_id"], saved
            if path == "left":
                run(binary, "edit", name, COMPOSE, "--expected-delta-id", saved["delta_id"],
                    "--replace", "postgres:base", "--with", f"postgres:{name}")
                saved = json.loads(run(binary, "read", name, COMPOSE, "--json"))
            ids[name] = saved["delta_id"]

    def authors():
        return {d["name"]: d["id"] for d in json.loads(run(binary, "status", "--json"))["deltas"]}

    assert authors() == ids
    script = root / "checker.py"
    script.write_bytes(Path(__file__).read_bytes())
    plan = root / "plan.json"
    plan.write_text(json.dumps(dict(groups=GROUPS, target_ref="refs/heads/main",
                                    command=[str(Path(sys.executable).resolve()), "-IB", str(script), "--check"],
                                    inputs=[str(script)])))
    proc = sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                    stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    seq = itertools.count(1)

    def call(name, **args):
        request = dict(jsonrpc="2.0", id=next(seq), method="tools/call",
                       params=dict(name=name, arguments=args))
        print(json.dumps(request), file=proc.stdin, flush=True)
        if not select.select([proc.stdout], [], [], 60)[0]:
            raise TimeoutError(name)
        reply = json.loads(proc.stdout.readline())
        assert reply["id"] == request["id"] and not reply["result"].get("isError"), reply
        result = reply["result"]
        structured = result["structuredContent"]
        assert json.loads(result["content"][0]["text"])["integration"] == structured["integration"]
        return structured

    def runs():
        return [json.loads(line) for line in (root / "runs").read_text().splitlines()]

    def completed():
        report = call("vepo_status", wait_for_integration=True)["integration"]
        rows = report["candidates"]
        assert [tuple(r["names"]) for r in rows] == PAIRS, rows
        assert len({r["delta_id"] for r in rows}) == 4, rows
        for row in rows:
            pair = tuple(row["names"])
            assert row["ids"] == [ids[n] for n in pair] and row["target"] == target, row
            assert row["publication_eligible"] is False and row["delta_id"], row
            assert row["status"] == ("failed" if pair == FAIL else "passed"), row
        by_pair = {tuple(row["names"]): row for row in rows}
        expected = []
        for pair, index in [(("oak", "blue"), 0), (("ash", "red"), 1)]:
            before, after = FAIL[index], pair[index]
            expected.append({
                "failed_index": PAIRS.index(FAIL),
                "passed_index": PAIRS.index(pair),
                "failed_build_id": by_pair[FAIL]["build_id"],
                "passed_build_id": by_pair[pair]["build_id"],
                "from": {"name": before, "delta_id": ids[before]},
                "to": {"name": after, "delta_id": ids[after]},
            })
        assert report["passing_substitutions"] == expected, report
        return rows

    try:
        for _ in range(3):
            read = call("vepo_read", delta="oak", path="left")
            assert read["integration"] is not None and read["content"] == "oak", read
        rows = completed()
        initial = runs()
        assert len(initial) == 4 and all(list(pair) in initial for pair in PAIRS), initial
        # The reported compositions are anonymous. GC must preserve their
        # actual contents until replacement or session shutdown.
        gc = json.loads(run(binary, "gc", "--json"))
        assert gc["dry_run"] is False, gc
        for row in rows:
            revision = row["delta_id"]
            assert revision not in ids.values()
            for path, name in zip(("left", "right"), row["names"]):
                saved = json.loads(run(binary, "read", revision, path, "--json"))
                assert saved["delta_id"] == revision and saved["content"] == name, saved
        for left, right in PAIRS:
            for author, path in [(left, "right"), (right, "left")]:
                read = call("vepo_read", delta=author, path=path)
                assert read["content"] == "base" and read["delta_id"] == ids[author], read
                assert read["integration"]["candidates"] == rows, read
        assert authors() == ids and runs() == initial
        # Reserve the fixture's first slot so the next two checks use a shifted slot.
        with (root / "pool/repo/slot-0.lock").open("r+") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            edit = call("vepo_edit", delta="oak", path="note", content="oak only",
                        expected_delta_id=ids["oak"])
            assert edit["parent_delta_id"] == ids["oak"] != edit["delta_id"], edit
            ids["oak"] = edit["delta_id"]
            updated = completed()
        ports = [json.loads(line) for line in (root / "ports").read_text().splitlines()]
        assert [slot for slot, *_ in ports] == [0, 0, 0, 0, 1, 1], ports
        for slot, selected, projected, _ in ports:
            assert selected == projected, (slot, selected, projected)
        assert not any(overrides for *_, overrides in ports), ports
        for old, new in zip(rows, updated):
            if old["names"][0] == "oak":
                assert new["delta_id"] != old["delta_id"], new
            else:
                assert new == old, new
        for name, revision in ids.items():
            read = call("vepo_read", delta=name, path="note")
            assert read["delta_id"] == revision and read["exists"] == (name == "oak"), read
            if name == "oak":
                assert read["content"] == "oak only", read
            assert read["integration"]["candidates"] == updated, read
        proc.stdin.close()
        assert proc.wait(timeout=15) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
    # The final four anonymous results are no longer pinned.
    gc = json.loads(run(binary, "gc", "--json"))
    assert gc["pruned_deltas"] >= len(updated), gc
    final = runs()
    assert final[:4] == initial and sorted(final[4:]) == [
        ["oak", "blue", "edited"], ["oak", "red", "edited"]
    ], final
    assert authors() == ids and run("git", "rev-parse", "HEAD").decode().strip() == target
    print("Verified four initial trees, one deliberate failure and exactly two reruns after one edit.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(check())
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve())
