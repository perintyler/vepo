#!/usr/bin/env python3
"""Paired, synthetic feedback diagnostic for a Vepo CLI supporting mcp --integrate.

python3 -IB scripts/bench_integration_feedback.py --vepo target/release/vepo --rounds 4

Both arms have a persistent MCP server, the same ordered pins and one worker.
The manual controller memoizes by pin pair (fixed target, inputs and command).
A fresh pool per arm starts cold. Repeat and revision events use the warm pool.
Timings cover the common author read through receiving the complete matrix,
including a deliberate stale-write race on refresh. They exclude fixture and
server setup. RPC counts measure controller work, not human or model effort.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import select
import shutil
import statistics
import subprocess as sp
import sys
import tempfile
import time


GROUPS = [["oak", "ash"], ["red", "blue"]]
PAIRS = list(itertools.product(*GROUPS))
FAIL = ("ash", "blue")


def require(condition, detail):
    if not condition:
        raise RuntimeError(detail)


def wait(path):
    deadline = time.monotonic() + 20
    while not path.exists():
        require(time.monotonic() < deadline, "timeout waiting for " + path.name)
        time.sleep(0.005)


def checker(root):
    # Inspect the actual checkout, independently of controller and MCP results.
    files = {path.name: path for path in Path.cwd().iterdir() if path.name not in (".git", ".vepo")}
    require(set(files) == {"left", "right"}, sorted(files))
    require(all(p.is_file() and not p.is_symlink() and not (p.stat().st_mode & 0o111)
                for p in files.values()), "unexpected leaf kind or mode")
    left, right = (files[p].read_bytes().decode("ascii") for p in ("left", "right"))
    if left == "fixed" and not (root / "released").exists():
        (root / "running").touch()
        wait(root / "released")
    with (root / "executions").open("a") as log:
        print(json.dumps([left, right]), file=log)
    return int((left, right) == FAIL)


def exercise(root, binary, order):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_CACHE_DIR=str(root / "cache"),
               VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1",
               GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, timeout=30)

    run("git", "init", "-qb", "main")
    for path in ("left", "right"):
        (repo / path).write_text("base")
    run("git", "add", ".")
    run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", "fixture")
    target = run("git", "rev-parse", "HEAD").decode().strip()
    run(binary, "init")

    def edit(name, path, old, new):
        pin = json.loads(run(binary, "read", name, path, "--json"))["delta_id"]
        run(binary, "edit", name, path, "--expected-delta-id", pin, "--replace", old, "--with", new)
        return json.loads(run(binary, "read", name, path, "--json"))["delta_id"]

    initial = {}
    for group, path in zip(GROUPS, ["left", "right"]):
        for name in group:
            run(binary, "new", name)
            initial[name] = edit(name, path, "base", name)
    run(binary, "fork", initial["ash"], "repair")
    repair = edit("repair", "left", "ash", "fixed")
    # Restore the complete store at its original location before each arm.
    snapshot = root / "snapshot"
    repo.rename(snapshot)
    script = root / "checker.py"
    script.write_bytes(Path(__file__).read_bytes())
    command = [str(Path(sys.executable).resolve()), "-IB", str(script), "--check"]
    plan = root / "plan.json"
    plan.write_text(json.dumps(dict(groups=GROUPS, target_ref="refs/heads/main",
                                    command=command, inputs=[str(script)])))

    def race():
        wait(root / "running")
        try:
            attempt = sp.run([binary, "edit", "ash", "left", "--expected-delta-id", initial["ash"],
                              "--replace", "fixed", "--with", "stale"],
                             env=env, cwd=repo, timeout=10, capture_output=True)
            require(attempt.returncode and b"stale" in attempt.stderr.lower(), attempt.stderr)
        finally:
            (root / "released").touch()

    def arm(name):
        automatic = name == "automatic"
        load = os.getloadavg()
        shutil.copytree(snapshot, repo, symlinks=True)
        args = [binary, "mcp"] + (["--integrate", str(plan)] if automatic else [])
        proc = sp.Popen(args, cwd=repo, env=env, stdin=sp.PIPE, stdout=sp.PIPE, text=True)
        calls = []

        def call(tool, **arguments):
            calls.append(tool)
            req = dict(jsonrpc="2.0", id=len(calls), method="tools/call",
                       params=dict(name=tool, arguments=arguments))
            print(json.dumps(req), file=proc.stdin, flush=True)
            require(select.select([proc.stdout], [], [], 60)[0], "MCP timeout " + tool)
            response = json.loads(proc.stdout.readline())
            require(response["id"] == len(calls) and not response["result"].get("isError"), response)
            return response["result"]["structuredContent"]

        pins = initial.copy()
        rows = []
        cache = {}
        executions = root / "executions"
        try:
            call("vepo_status")  # Start both servers without scheduling a matrix.
            with ThreadPoolExecutor(max_workers=1) as pool:
                for event in ("initial", "repeat", "refresh"):
                    if event == "refresh":
                        run(binary, "fork", repair, "ash", "--force")
                        pins["ash"] = repair
                        stale = pool.submit(race)
                    previous = executions.read_text().splitlines() if executions.exists() else []
                    requests = len(calls)
                    start = time.monotonic_ns()
                    read = call("vepo_read", delta="ash", path="left")
                    require(read["delta_id"] == pins["ash"], read)
                    if automatic:
                        matrix = read["integration"]["candidates"]
                        # Consume a completed feedback snapshot directly on a warm read.
                        if len(matrix) != len(PAIRS) or any(r["status"] == "pending" for r in matrix):
                            result = call("vepo_status", wait_for_integration=True)
                            matrix = result["integration"]["candidates"]
                    else:
                        matrix = []
                        for pair in PAIRS:
                            key = tuple(pins[n] for n in pair)
                            if key not in cache:
                                cache[key] = call("vepo_verify", deltas=key, command=command)
                            matrix.append(cache[key])
                    elapsed = (time.monotonic_ns() - start) / 1e6
                    if event == "refresh":
                        stale.result()
                    expected = []
                    require(len(matrix) == len(PAIRS), matrix)
                    require(len({r["delta_id"] for r in matrix}) == len(PAIRS), "duplicate candidate")
                    if automatic:
                        require([tuple(r["names"]) for r in matrix] == PAIRS, matrix)
                    for pair, row in zip(PAIRS, matrix):
                        actual = ("fixed", pair[1]) if event == "refresh" and pair[0] == "ash" else pair
                        if event == "initial" or actual != pair:
                            expected.append(actual)
                        require(row["ids" if automatic else "pinned_delta_ids"] == [pins[n] for n in pair]
                                and row["target" if automatic else "base_oid"] == target
                                and row["status"] == ("failed" if actual == FAIL else "passed")
                                and row["exit_code"] == int(actual == FAIL)
                                and row["publication_eligible"] is False, row)
                    executed = [tuple(json.loads(line)) for line in executions.read_text().splitlines()[len(previous):]]
                    require(sorted(executed) == sorted(expected), (matrix, executed))
                    rows.append(dict(event=event, feedback_ms=elapsed, rpcs=calls[requests:],
                                     statuses=[r["status"] for r in matrix], executions=executed,
                                     delta_ids=[r["delta_id"] for r in matrix],
                                     stale_edit_rejected_during_check=event == "refresh",
                                     reused=len(matrix) - len(executed)))
            proc.stdin.close()
            require(proc.wait(timeout=15) == 0, "MCP shutdown")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
        status = json.loads(run(binary, "status", "--json"))
        require(status["head"] == target and {d["name"]: d["id"] for d in status["deltas"]}
                == dict(pins, repair=repair), status)
        for path in (repo, root / "pool", root / "data", root / "cache"):
            if path.exists():
                path.rename(root / (name + "-" + path.name))
        for marker in ("executions", "running", "released"):
            (root / marker).unlink()
        # Count each distinct pair of revisions exactly once, including rejected outcomes.
        seconds = sum(r["feedback_ms"] for r in rows) / 1000
        return dict(events=rows, start_load=load, feedback_seconds=seconds, diagnostic_outcomes_per_s=6 / seconds,
                    passing_pairs_per_s=5 / seconds, feedback_rpcs=len(calls) - 1)

    return dict(order=order, target=target, pins=initial, repair=repair,
                arms={name: arm(name) for name in order})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", required=True, type=Path)
    parser.add_argument("--rounds", type=int, default=4)
    args = parser.parse_args()
    require(args.rounds > 0, "rounds must be positive")
    binary = args.vepo.resolve(strict=True)
    trials = []
    for i in range(args.rounds):
        order = ["manual", "automatic"]
        with tempfile.TemporaryDirectory(suffix=".noindex") as tmp:
            trials.append(exercise(Path(tmp).resolve(), binary, order[::-1] if i % 2 else order))
    ratios = [t["arms"]["manual"]["feedback_seconds"] / t["arms"]["automatic"]["feedback_seconds"]
              for t in trials]
    print(json.dumps(dict(vepo=sp.check_output([binary, "--version"], text=True).strip(),
                          sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), platform=platform.platform(),
                          pairs=PAIRS, python=platform.python_version(),
                          git=sp.check_output(["git", "--version"], text=True).strip(),
                          median_paired_speedup=statistics.median(ratios), trials=trials), indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(checker(Path(__file__).parent))
    main()
