"""Run python3 -IB examples/integration/isolation.py /absolute/path/to/vepo."""

from contextlib import contextmanager
import itertools
import json
import os
from pathlib import Path
import select
import subprocess as sp
import sys
import tempfile


def fixture(root, binary):
    repo = root / "repo"
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(root), TMPDIR=str(root),
               VEPO_DATA_DIR=str(root / "data"), VEPO_SKELETON_DIR=str(root / "pool"),
               GIT_CONFIG_NOSYSTEM="1", VEPO_NO_SHIM="1",
               GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid")

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, timeout=30, text=True).strip()

    run("git", "init", "-qb", "main")
    for name in "abc":
        (repo / name).write_text("0")
    run("git", "add", ".")
    run("git", "commit", "-qm", "fixture")
    run(binary, "init")
    ids = {}
    for name in "abc":
        run(binary, "new", name)
        ids[name] = json.loads(run(binary, "edit", name, name, "--replace", "0", "--with", "1",
                                   "--json"))["delta_id"]
    return repo, env, ids


@contextmanager
def session(repo, binary, env, plan):
    if isinstance(plan, dict):
        path = repo.parent / "plan.json"
        path.write_text(json.dumps(plan))
        plan = path
    proc = sp.Popen([binary, "mcp", "--integrate", plan], cwd=repo, env=env,
                    stdin=sp.PIPE, stdout=sp.PIPE, text=True)
    numbers = itertools.count(1)

    def call(name, **arguments):
        request = dict(jsonrpc="2.0", id=next(numbers), method="tools/call",
                       params=dict(name=name, arguments=arguments))
        print(json.dumps(request), file=proc.stdin, flush=True)
        if not select.select([proc.stdout], [], [], 60)[0]:
            raise TimeoutError(request)
        response = json.loads(proc.stdout.readline())
        assert response["id"] == request["id"], response
        result = response["result"]
        assert not result.get("isError"), result
        body = result["structuredContent"]
        assert json.loads(result["content"][0]["text"])["integration"] == body["integration"]
        assert body["integration"]["publication_eligible"] is False
        assert "private-subset" not in json.dumps(result)
        return body

    try:
        yield call
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=15)
        except sp.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
        assert proc.returncode == 0


CHECK = r"""
bits=$(cat a b c)
echo "$bits" >> "$1"
case "$bits" in
    111) echo 'VEPO_FEEDBACK: full failure' >&2 ;;
    *) echo 'private-subset stdout'; echo 'VEPO_FEEDBACK: private-subset stderr' >&2 ;;
esac
case "$bits" in 11*) exit 1 ;; esac
"""


def check_events(repo, binary, env, expected):
    events = []
    for path in sorted((Path(env["VEPO_DATA_DIR"]) / "events").glob("*.jsonl")):
        for line in path.read_text().splitlines():
            event = json.loads(line)
            if event["kind"] == "integration":
                assert all(marker not in line for marker in ("private-subset", "full failure", str(repo)))
                assert event["outcome"] == "failed" and event["repo_id"], event
                assert event["queue_us"] >= 0 and event["duration_us"] > 0, event
                events.append((event["additional_checks"], event["checks_reused"]))
    assert events == expected, events

    report = json.loads(sp.check_output([binary, "stats", "--repo-only", "--json"],
                                        cwd=repo, env=env, timeout=30))["integration"]
    assert report["by_outcome"] == {"failed": len(expected)}, report
    for key in ("queue", "evaluation", "total"):
        assert report[key]["samples"] == len(expected), report
    assert report["additional_checks"] == sum(n for n, _ in expected), report
    assert report["checks_reused"] == sum(n for _, n in expected), report


def exercise(root, binary):
    repo, env, ids = fixture(root, binary)
    log = root / "runs"
    plan = dict(groups=[["a"], ["b"], ["c"]], target_ref="refs/heads/main",
                command=["/bin/sh", "-ec", CHECK, "check", str(log)])
    expected = []
    full = None
    for budget, enabled, compact in (
        (None, True, False), (1, True, False), (256, True, False),
        (256, True, True), (1, False, False),
    ):
        log.write_text("")
        options = {} if budget is None else dict(isolate_budget=budget)
        if compact:
            options["compact_reports"] = True
        worker_env = env if enabled else dict(env, VEPO_EVENTS="off")
        with session(repo, binary, worker_env, {**plan, **options}) as call:
            call("vepo_read", delta="a", path="a")
            report = call("vepo_status", wait_for_integration=True)["integration"]
            row, = report["candidates"]
            assert len(row["build_id"]) == 64
            if compact:
                assert report["compact_reports"] is True
                assert "build_inputs" not in row and "pinned_delta_ids" not in row
                # Each session composes a fresh Delta, so its build ID can differ.
                for key in ("profile", "target", "names", "ids", "isolation"):
                    assert row[key] == full[key], key
            else:
                assert "compact_reports" not in report
                assert row["pinned_delta_ids"] == row["ids"]
                assert row["build_inputs"]["profile"] == row["profile"]
                if budget == 256:
                    full = row
            assert row["names"] == list("abc") and row["ids"] == list(ids.values()), row
            assert row["status"] == "failed" and row["exit_code"] == 1, row
            assert "detail" not in row and row["publication_eligible"] is False
            if budget is None:
                assert "isolation" not in row
            else:
                info = row["isolation"]
                assert "observations" not in info
                assert info["budget"] == budget and info["checks_reused"] == 1, info
                assert info["additional_checks"] == min(budget, 7), info
                assert info["sources"] == [dict(name=k, delta_id=v) for k, v in ids.items()]
                assert info["complete"] == (budget == 256)
                assert info["minimal_failures"] == ([["a", "b"]] if budget == 256 else []), info
            for name in ids:
                author = call("vepo_read", delta=name, path=name)["integration"]
                feedback, = author["feedback"]
                assert feedback["detail"] == "full failure", feedback
                if compact:
                    assert author["compact_reports"] is True
                    assert author["candidates"] == [row]
                for key in ("names", "ids", "profile", "target", "delta_id", "build_id"):
                    assert feedback[key] == row[key], key
                if budget is None:
                    assert "isolation" not in feedback
                else:
                    assert feedback["isolation"] == row["isolation"]
        # Count real private checkouts, including the full row, independently of the report.
        runs = log.read_text().splitlines()
        assert runs[0] == "111"
        if budget == 256:
            assert sorted(runs) == [f"{mask:03b}" for mask in range(8)], runs
        else:
            assert runs == (["111", "000"] if budget else ["111"]), runs

        # The worker has exited. Reading each author's feedback must not count
        # as another evaluation, and opting out must leave no integration event.
        if enabled:
            expected.append((len(runs) - 1, int(budget is not None)))
        check_events(repo, binary, env, expected)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
    print("Verified bounded integration isolation, full-row reuse and private subset output.")
