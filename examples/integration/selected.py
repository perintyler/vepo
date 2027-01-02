"""Run python3 -B examples/integration/selected.py /absolute/path/to/vepo."""

import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time

from isolation import fixture, session


# The fixture authors own source (a), documentation (b) and expected output (c).
# These trusted native commands append to an independent execution log. The log
# never affects the result. Only the selected files and upstream output do.
BUILD = r"""
test ! -e b && test ! -e c || exit 2
IFS= read -r src < a || test -n "$src"
printf 'build %s\n' "$src" >> "$1"
printf '%s\n' "${src%%#*}" > product
"""
TEST = r"""
test ! -e a && test ! -e b || exit 2
IFS= read -r actual < product
IFS= read -r expected < c || test -n "$expected"
printf 'test %s %s\n' "$actual" "$expected" >> "$1"
if test "$actual" != "$expected"; then
    echo 'VEPO_FEEDBACK: product differs from expectation' >&2
    exit 1
fi
"""


def exercise(root, binary):
    repo, env, ids = fixture(root, binary)
    log = root / "runs"

    def run(*args):
        return sp.check_output(args, cwd=repo, env=env, timeout=30, text=True).strip()

    def step(name, source, script, **kwargs):
        return dict(name=name, inputs={"PathPrefixes": [source]}, cacheable=True,
                    command=["/bin/sh", "-ec", script, name, str(log)], **kwargs)

    target = run("git", "rev-parse", "HEAD")
    plan = dict(groups=[["a"], ["b"], ["c"]], target_ref="refs/heads/main",
                trusted_selected=True, selected_compute=dict(steps=[
                    step("build", "a", BUILD, outputs=["product"]),
                    step("test", "c", TEST, deps=["build"]),
                ]))
    builds = set()
    candidates = set()

    with session(repo, binary, env, plan) as call:
        def edit(name, content):
            result = call("vepo_edit", delta=name, path=name, content=content,
                          expected_delta_id=ids[name])
            assert result["parent_delta_id"] == ids[name] != result["delta_id"], result
            ids[name] = result["delta_id"]

        def check(build, test, failed=False):
            report = call("vepo_status", wait_for_integration=True)["integration"]
            row, = report["candidates"]
            assert row["execution"] == "selected" and row["publication_eligible"] is False, row
            assert row["status"] == ("failed" if failed else "passed"), row
            assert row["exit_code"] == int(failed) and row["verified"] is (not failed), row
            assert [s["status"] for s in row["steps"]] == [build, test], row
            assert [s["exit_code"] for s in row["steps"]] == [0, int(failed)], row
            assert "product differs" not in json.dumps(report), report
            proof = row["build_inputs"]
            assert row["target"] == row["base_oid"] == proof["base_oid"] == target
            assert row["names"] == list(ids) and row["ids"] == list(ids.values())
            assert row["ids"] == row["pinned_delta_ids"] == proof["pinned_delta_ids"]
            assert row["profile"] == proof["profile"]
            assert row["input_digest"] == proof["projected_digest"]
            assert row["delta_id"] == proof["delta_id"] and row["delta_id"] not in candidates
            assert len(row["build_id"]) == 64 and row["build_id"] not in builds
            candidates.add(row["delta_id"])
            builds.add(row["build_id"])

            author = call("vepo_read", delta="a", path="a")["integration"]
            assert author["candidates"] == [row]
            if failed:
                feedback, = author["feedback"]
                assert feedback["detail"] == "product differs from expectation", feedback
                for key in ("names", "ids", "profile", "target", "delta_id",
                            "build_id", "publication_eligible"):
                    assert feedback[key] == row[key], key
            else:
                assert not author["feedback"]
            return row

        call("vepo_read", delta="a", path="a")
        cold = check("Executed", "Executed")
        edit("b", "updated docs")
        warm = check("CacheHit", "CacheHit")
        assert warm["input_digest"] == cold["input_digest"]
        assert run(binary, "read", warm["delta_id"], "b") == "updated docs"

        edit("a", "1#comment")
        cutoff = check("Executed", "EarlyCutoff")
        before, after = cold["steps"], cutoff["steps"]
        assert before[0]["compute_key"] != after[0]["compute_key"]
        assert before[0]["artifact_digest"] == after[0]["artifact_digest"] is not None
        assert before[1]["compute_key"] == after[1]["compute_key"]

        edit("a", "2")
        bad = check("Executed", "Executed", failed=True)
        assert bad["steps"][0]["artifact_digest"] != before[0]["artifact_digest"]
        edit("b", "more docs")
        retry = check("CacheHit", "Executed", failed=True)
        assert retry["input_digest"] == bad["input_digest"]
        edit("c", "2")
        check("CacheHit", "Executed")

    runs = log.read_text().splitlines()
    assert runs == ["build 1", "test 1 1", "build 1#comment", "build 2",
                    "test 2 1", "test 2 1", "test 2 2"], runs
    # Shutdown joins the worker, including the last attempt's event write.
    stats = json.loads(run(binary, "stats", "--repo-only", "--json"))["integration"]
    assert stats["by_outcome"] == {"passed": 4, "failed": 2}, stats
    assert stats["steps"] == {
        "executed": len(runs),
        "cache_hit": 4,
        "batch_hit": 0,
        "inflight_coalesced": 0,
        "early_cutoff": 1,
        "skipped_failed_dep": 0,
    }, stats
    assert run("git", "rev-parse", "HEAD") == target
    assert not run("git", "diff", "HEAD", "--", "a", "b", "c")


def superseded(root, binary):
    """A discarded result still consumed compute, but must never reach the author."""
    repo, env, ids = fixture(root, binary)
    started = root / "started"
    release = root / "release"
    script = """
        if [ ! -f "$1" ]; then
            : > "$1"
            i=0
            while [ ! -f "$2" ]; do
                i=$((i+1))
                test "$i" -le 500 || exit 2
                /bin/sleep 0.02
            done
            echo "VEPO_FEEDBACK: stale diagnostic" >&2
            exit 1
        fi
    """
    step = dict(name="check", cacheable=False,
                command=["/bin/sh", "-ec", script, "check", str(started), str(release)])
    plan = dict(groups=[["a"]], target_ref="refs/heads/main",
                trusted_selected=True, selected_compute=dict(steps=[step]))
    with session(repo, binary, env, plan) as call:
        call("vepo_read", delta="a", path="a")
        try:
            deadline = time.monotonic() + 10
            while not started.exists():
                if time.monotonic() > deadline:
                    raise TimeoutError("first check did not start")
                time.sleep(0.02)
            saved = call("vepo_edit", delta="a", path="a", content="updated",
                         expected_delta_id=ids["a"])
        finally:
            release.touch()
        report = call("vepo_status", wait_for_integration=True)["integration"]
        row, = report["candidates"]
        assert row["status"] == "passed" and row["ids"] == [saved["delta_id"]], row
        assert not call("vepo_read", delta="a", path="a")["integration"]["feedback"]
    stats = json.loads(sp.check_output([binary, "stats", "--repo-only", "--json"],
                                      cwd=repo, env=env, text=True, timeout=30))["integration"]
    assert stats["by_outcome"] == {"superseded": 1, "passed": 1}, stats
    assert stats["steps"]["executed"] == 2, stats


def bounded(root, binary):
    """Hold two workers at independent gates and release only one to admit c."""
    repo, env, ids = fixture(root, binary)
    script = r"""
        case "$(/bin/cat a b c)" in
            100) name=a ;;
            010) name=b ;;
            001) name=c ;;
            *) exit 2 ;;
        esac
        printf '%s\n' "$name" >> "$1/runs"
        if [ "$name" = c ]; then
            test -f "$1/a-done" || exit 3
        fi
        : > "$1/$name-started"
        i=0
        while [ ! -f "$1/$name-release" ]; do
            i=$((i+1))
            test "$i" -le 1500 || exit 4
            /bin/sleep 0.02
        done
        : > "$1/$name-done"
    """
    step = dict(name="check", cacheable=False,
                command=["/bin/sh", "-ec", script, "check", str(root)])
    plan = dict(groups=[["a", "b", "c"]], target_ref="refs/heads/main",
                trusted_selected=True, selected_jobs=2, selected_compute=dict(steps=[step]))

    def wait_started(*names):
        deadline = time.monotonic() + 10
        while not all((root / f"{name}-started").exists() for name in names):
            if time.monotonic() > deadline:
                raise TimeoutError(f"checks did not start: {names}")
            time.sleep(0.02)

    with session(repo, binary, env, plan) as call:
        try:
            call("vepo_read", delta="a", path="a")
            wait_started("a", "b")
            assert not (root / "c-started").exists()
            (root / "a-release").touch()
            wait_started("c")
            active = call("vepo_status")["integration"]["candidates"]
            assert [row["status"] for row in active] == ["passed", "pending", "pending"], active
        finally:
            for name in ids:
                (root / f"{name}-release").touch()
        rows = call("vepo_status", wait_for_integration=True)["integration"]["candidates"]
        assert [row["names"] for row in rows] == [[name] for name in ids], rows
        assert [row["ids"] for row in rows] == [[pin] for pin in ids.values()], rows
        assert all(row["status"] == "passed" and row["steps"][0]["status"] == "Executed"
                   for row in rows), rows
        assert call("vepo_read", delta="b", path="b")["integration"]["candidates"] == rows
        assert call("vepo_status", wait_for_integration=True)["integration"]["candidates"] == rows
    assert sorted((root / "runs").read_text().splitlines()) == ["a", "b", "c"]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
    with tempfile.TemporaryDirectory() as temp:
        superseded(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
    with tempfile.TemporaryDirectory() as temp:
        bounded(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
    print("Verified selected integration reuse, cutoff, failure retry, repair and worker limits.")
