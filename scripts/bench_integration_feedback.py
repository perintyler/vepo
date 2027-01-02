#!/usr/bin/env python3
"""Paired, synthetic feedback diagnostic for a Vepo CLI supporting mcp --integrate.

python3 -IB scripts/bench_integration_feedback.py --vepo target/release/vepo --rounds 4

Both arms have a persistent MCP server, the same ordered pins and one worker.
The manual controller memoizes by pin pair (fixed target, inputs and command).
A fresh pool per arm starts cold. Repeat and revision events use the warm pool.
Timings cover the common author read through receiving the complete matrix,
including a deliberate stale-write race on refresh. They exclude fixture and
server setup. RPC counts and UTF-8 line sizes measure controller work. They exclude model
usage, the independent author and fixture setup. Timed RPCs exclude warmup
and final audits. Session counts include both. Waited child CPU covers the
whole session from server launch through shutdown including background
authors and CLI calls. It may omit detached descendants. No tokens or model
costs are estimated. Integration telemetry is read after shutdown and may be
absent on older builds. Subset reuse and matrix reuse count different things.

With --author-edits N both arms also allow another author to read, edit and
confirm N saves on an unplanned Delta during each non-repeat window.
The author advances at full speed, without simulated think time. The repeat
window stays idle as a memoization control. Overlap is wall time shared by
the two observed operations, not CPU savings. Compare critical path times
including both jobs, since a slow controller can hide behind a slower writer.

--advance-author adds a fourth event. While the first provisional check is
inside the checker, an external guarded edit turns that pass into a failure.
The measured save-to-matrix window begins when the edit command returns.
The two final edits have identical source and parent. Each arm gets a fresh
provenance timestamp, so the resulting revision IDs are recorded separately.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import resource
import select
import shutil
import statistics
import subprocess as sp
import sys
import tempfile
import time


GROUPS = [["oak", "ash"], ["red", "blue"]]
PAIRS = list(itertools.product(*GROUPS))
FAILURES = {("ash", "blue"), ("regressed", "red")}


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
    if left == "provisional":
        (root / "in-flight").touch()
        wait(root / "advanced")
    with (root / "executions").open("a") as log:
        print(json.dumps([left, right]), file=log)
    return int((left, right) in FAILURES)


def waited_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def exercise(root, binary, order, author_edits, integration_only, advance_author, compact_reports=False):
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
    extra = dict(repair=repair)
    if advance_author:
        run(binary, "fork", repair, "provisional")
        extra["provisional"] = edit("provisional", "left", "fixed", "provisional")
    if author_edits:
        run(binary, "fork", initial["oak"], "wip")
    # Restore the complete store at its original location before each arm.
    snapshot = root / "snapshot"
    repo.rename(snapshot)
    script = root / "checker.py"
    script.write_bytes(Path(__file__).read_bytes())
    command = [str(Path(sys.executable).resolve()), "-IB", str(script), "--check"]
    plan = root / "plan.json"
    config = dict(groups=GROUPS, target_ref="refs/heads/main", command=command, inputs=[str(script)])
    if compact_reports:
        config["compact_reports"] = True
    plan.write_text(json.dumps(config))

    def race():
        wait(root / "running")
        try:
            attempt = sp.run([binary, "edit", "ash", "left", "--expected-delta-id", initial["ash"],
                              "--replace", "fixed", "--with", "stale"],
                             env=env, cwd=repo, timeout=10, capture_output=True)
            require(attempt.returncode and b"stale" in attempt.stderr.lower(), attempt.stderr)
        finally:
            (root / "released").touch()

    def advance():
        wait(root / "in-flight")
        try:
            run(binary, "edit", "ash", "left", "--expected-delta-id", extra["provisional"],
                "--replace", "provisional", "--with", "regressed")
            return time.monotonic_ns()
        finally:
            (root / "advanced").touch()

    def write_independently(start, pin, event):
        # This writer gets its own checkout-free Delta and never touches a
        # candidate. Each save depends on the preceding confirmed revision.
        def offset():
            return (time.monotonic_ns() - start) / 1e6

        saves = []
        for i in range(author_edits):
            begin = offset()
            before = json.loads(run(binary, "read", "wip", "left", "--json"))
            require(before["delta_id"] == pin, before)
            updated = f"{event}-{i}"
            run(binary, "edit", "wip", "left", "--expected-delta-id", pin,
                "--replace", before["content"], "--with", updated)
            after = json.loads(run(binary, "read", "wip", "left", "--json"))
            require(after["content"] == updated and after["delta_id"] != pin, after)
            pin = after["delta_id"]
            saves.append(dict(start_ms=begin, confirmed_ms=offset(), pin=pin))
        return saves

    def arm(name):
        automatic = name == "automatic"
        load = os.getloadavg()
        shutil.copytree(snapshot, repo, symlinks=True)
        args = [binary, "mcp"] + (["--integrate", str(plan)] if automatic else [])
        cpu_start = waited_cpu()
        proc = sp.Popen(args, cwd=repo, env=env, stdin=sp.PIPE, stdout=sp.PIPE, encoding="utf-8")
        calls = []
        sizes = []

        def call(tool, **arguments):
            calls.append(tool)
            req = dict(jsonrpc="2.0", id=len(calls), method="tools/call",
                       params=dict(name=tool, arguments=arguments))
            request = json.dumps(req)
            print(request, file=proc.stdin, flush=True)
            require(select.select([proc.stdout], [], [], 60)[0], "MCP timeout " + tool)
            line = proc.stdout.readline()
            sizes.append((len(request.encode()) + 1, len(line.encode())))
            response = json.loads(line)
            require(response["id"] == len(calls) and not response["result"].get("isError"), response)
            body = response["result"]["structuredContent"]
            if automatic and compact_reports and body.get("integration", {}).get("candidates"):
                require(body["integration"].get("compact_reports") is True, "missing compact report")
                for row in body["integration"]["candidates"]:
                    require("build_inputs" not in row and "pinned_delta_ids" not in row, row)
            return body

        pins = initial.copy()
        wip = pins["oak"]
        rows = []
        cache = {}
        executions = root / "executions"
        try:
            call("vepo_status")  # Start both servers without scheduling a matrix.
            with ThreadPoolExecutor(max_workers=2) as pool:
                events = ["initial", "repeat", "refresh"]
                if advance_author:
                    events.append("advance")
                for event in events:
                    if event == "advance":
                        pins["ash"] = extra["provisional"]
                        run(binary, "fork", pins["ash"], "ash", "--force")
                        moving = pool.submit(advance)
                    if event == "refresh":
                        run(binary, "fork", repair, "ash", "--force")
                        pins["ash"] = repair
                        stale = pool.submit(race)
                    previous = executions.read_text().splitlines() if executions.exists() else []
                    requests = len(calls)
                    start = time.monotonic_ns()
                    author = None
                    if author_edits and event != "repeat":
                        author = pool.submit(write_independently, start, wip, event)
                    read = call("vepo_read", delta="ash", path="left")
                    require(read["delta_id"] == pins["ash"], read)
                    movement = {}
                    if event == "advance":
                        if not automatic:
                            # The explicit controller checks one immutable pair at
                            # a time. Discard the completed result after supersession.
                            old = [pins["ash"], pins["red"]]
                            obsolete = call("vepo_verify", deltas=old, command=command)
                            require(obsolete["pinned_delta_ids"] == old and obsolete["status"] == "passed",
                                    obsolete)
                        saved = moving.result()
                        read = call("vepo_read", delta="ash", path="left")
                        require(read["content"] == "regressed" and read["delta_id"] != pins["ash"], read)
                        pins["ash"] = read["delta_id"]
                        movement = dict(old_pin=extra["provisional"], new_pin=pins["ash"],
                                        saved_ms=(saved - start) / 1e6)
                        if automatic:
                            for row in read["integration"]["candidates"] + read["integration"]["feedback"]:
                                require(row["ids"] == [pins[n] for n in row["names"]], row)
                    if automatic:
                        matrix = read["integration"]["candidates"]
                        # Consume a completed feedback snapshot directly on a warm read.
                        if len(matrix) != len(PAIRS) or any(r["status"] == "pending" for r in matrix):
                            options = {"integration_only": True} if integration_only else {}
                            result = call("vepo_status", wait_for_integration=True, **options)
                            if integration_only:
                                require("deltas" not in result, "server ignored integration_only")
                            matrix = result["integration"]["candidates"]
                    else:
                        matrix = []
                        for pair in PAIRS:
                            key = tuple(pins[n] for n in pair)
                            if key not in cache:
                                cache[key] = call("vepo_verify", deltas=key, command=command)
                            matrix.append(cache[key])
                    elapsed = (time.monotonic_ns() - start) / 1e6
                    timed_calls = calls[requests:]
                    timed_sizes = sizes[requests:]
                    if event == "advance":
                        movement["save_to_matrix_ms"] = elapsed - movement["saved_ms"]
                    if event == "refresh":
                        stale.result()
                    saves = author.result() if author else []
                    if saves:
                        wip = saves[-1]["pin"]
                    author_done = saves[-1]["confirmed_ms"] if saves else 0
                    overlap = sum(max(0, min(elapsed, save["confirmed_ms"]) - save["start_ms"])
                                  for save in saves)
                    if event == "advance":
                        # Audit the final author-facing response outside the timed interval.
                        current = call("vepo_read", delta="ash", path="left")
                        require(current["delta_id"] == pins["ash"] and current["content"] == "regressed", current)
                        if automatic:
                            failures = current["integration"]["feedback"]
                            require(len(failures) == 1 and failures[0]["ids"] == [pins["ash"], pins["red"]]
                                    and failures[0]["status"] == "failed"
                                    and failures[0]["delta_id"] == matrix[2]["delta_id"], failures)
                    expected = []
                    require(len(matrix) == len(PAIRS), matrix)
                    require(len({r["delta_id"] for r in matrix}) == len(PAIRS), "duplicate candidate")
                    if automatic:
                        require([tuple(r["names"]) for r in matrix] == PAIRS, matrix)
                    for pair, row in zip(PAIRS, matrix):
                        actual = pair
                        if pair[0] == "ash" and event in ("refresh", "advance"):
                            actual = ("fixed" if event == "refresh" else "regressed", pair[1])
                        if event == "initial" or actual != pair:
                            expected.append(actual)
                        if event == "advance":
                            # Compositions have distinct provenance. Verify projected content
                            # by the exact returned IDs before accepting either timing.
                            for field, value in zip(("left", "right"), actual):
                                leaf = json.loads(run(binary, "read", row["delta_id"], field, "--json"))
                                require(leaf["delta_id"] == row["delta_id"] and leaf["content"] == value
                                        and leaf["executable"] is False, leaf)
                        require(row["ids" if automatic else "pinned_delta_ids"] == [pins[n] for n in pair]
                                and row["target" if automatic else "base_oid"] == target
                                and row["status"] == ("failed" if actual in FAILURES else "passed")
                                and row["exit_code"] == int(actual in FAILURES)
                                and row["publication_eligible"] is False, row)
                    executed = [tuple(json.loads(line)) for line in executions.read_text().splitlines()[len(previous):]]
                    if event == "advance":
                        require(executed[:1] == [("provisional", "red")], executed)
                        movement["superseded_checks"] = executed.count(("provisional", "red"))
                        require(movement["superseded_checks"] == 1, executed)
                        require([r["delta_id"] for r in matrix[:2]] == rows[-1]["delta_ids"][:2],
                                "unaffected siblings changed")
                    require(sorted(executed[movement.get("superseded_checks", 0):]) == sorted(expected),
                            (matrix, executed))
                    rows.append(dict(event=event, feedback_ms=elapsed, rpcs=timed_calls,
                                     request_bytes=sum(x for x, _ in timed_sizes),
                                     response_bytes=sum(y for _, y in timed_sizes),
                                     saves=saves, author_done_ms=author_done, overlap_ms=overlap,
                                     exposed_wait_ms=max(0, elapsed - author_done),
                                     critical_path_ms=max(elapsed, author_done),
                                     statuses=[r["status"] for r in matrix], executions=executed,
                                     delta_ids=[r["delta_id"] for r in matrix],
                                     stale_edit_rejected_during_check=event == "refresh",
                                     reused=len(matrix) - len(expected), **movement))
            proc.stdin.close()
            require(proc.wait(timeout=15) == 0, "MCP shutdown")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(timeout=5)
        cpu = waited_cpu() - cpu_start
        status = json.loads(run(binary, "status", "--json"))
        if author_edits:
            pins["wip"] = wip
        require(status["head"] == target and {d["name"]: d["id"] for d in status["deltas"]}
                == dict(pins, **extra), status)
        telemetry = json.loads(run(binary, "stats", "--json")).get("integration")
        for path in (repo, root / "pool", root / "data", root / "cache"):
            if path.exists():
                path.rename(root / (name + "-" + path.name))
        markers = ["executions", "running", "released"]
        if advance_author:
            markers.extend(["in-flight", "advanced"])
        for marker in markers:
            (root / marker).unlink()
        # Count each distinct pair of revisions exactly once, including rejected outcomes.
        outcomes = 8 if advance_author else 6
        successes = 6 if advance_author else 5
        seconds = sum(r["feedback_ms"] for r in rows) / 1000
        critical = sum(r["critical_path_ms"] for r in rows) / 1000
        return dict(events=rows, start_load=load, feedback_seconds=seconds,
                    session_request_bytes=sum(x for x, _ in sizes),
                    session_response_bytes=sum(y for _, y in sizes),
                    session_rpcs=len(calls), session_waited_cpu_seconds=cpu,
                    integration=telemetry, diagnostic_outcomes_per_s=outcomes / seconds,
                    critical_path_seconds=critical, combined_outcomes_per_s=outcomes / critical,
                    exposed_wait_ms=sum(r["exposed_wait_ms"] for r in rows),
                    overlap_ms=sum(r["overlap_ms"] for r in rows),
                    passing_pairs_per_s=successes / seconds, feedback_rpcs=sum(len(r["rpcs"]) for r in rows))

    return dict(order=order, target=target, pins=initial, repair=repair,
                arms={name: arm(name) for name in order})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", required=True, type=Path)
    parser.add_argument("--rounds", type=int, default=4)
    parser.add_argument("--author-edits", type=int, default=0,
                        help="independent guarded saves per active window per arm (default 0)")
    parser.add_argument("--compact-reports", action="store_true",
                        help="request compact integration rows while preserving the outcome oracle")
    parser.add_argument("--integration-only", action="store_true",
                        help="ask compatible servers to skip full status on automatic barriers")
    parser.add_argument("--advance-author", action="store_true",
                        help="advance a planned revision while its old check is in flight")
    args = parser.parse_args()
    require(args.author_edits >= 0, "author-edits cannot be negative")
    require(args.rounds > 0, "rounds must be positive")
    binary = args.vepo.resolve(strict=True)
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    trials = []
    for i in range(args.rounds):
        order = ["manual", "automatic"]
        with tempfile.TemporaryDirectory(suffix=".noindex") as tmp:
            trials.append(exercise(Path(tmp).resolve(), binary, order[::-1] if i % 2 else order,
                                   args.author_edits, args.integration_only, args.advance_author,
                                   args.compact_reports))
    ratios = [t["arms"]["manual"]["feedback_seconds"] / t["arms"]["automatic"]["feedback_seconds"]
              for t in trials]
    critical_ratios = [t["arms"]["manual"]["critical_path_seconds"] /
                       t["arms"]["automatic"]["critical_path_seconds"] for t in trials]
    version = sp.check_output([binary, "--version"], text=True).strip()
    require(hashlib.sha256(binary.read_bytes()).hexdigest() == digest, "binary changed during trial")
    print(json.dumps(dict(vepo=version, sha256=digest, platform=platform.platform(),
                          advance_author=args.advance_author, compact_reports=args.compact_reports,
                          author_edits=args.author_edits, integration_only=args.integration_only,
                          median_paired_critical_speedup=statistics.median(critical_ratios),
                          pairs=PAIRS, python=platform.python_version(),
                          git=sp.check_output(["git", "--version"], text=True).strip(),
                          median_paired_speedup=statistics.median(ratios), trials=trials), indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sys.exit(checker(Path(__file__).parent))
    main()
