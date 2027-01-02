"""python3 -B examples/integration/isolation_freshness.py /absolute/path/to/vepo"""

import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import time

from isolation import fixture, session


# Block at the failing A+B subset. The earlier singletons passed, so allowing
# this stale failure to finish could incorrectly blame A and B after A changes.
CHECK = r"""
flags="$(cat a)$(cat b)$(cat c)"
echo "$flags" >> "$1/runs"
if test "$flags" = 110; then
    touch "$1/held"
    i=0
    until test -e "$1/go"; do
        i=$((i+1)); test "$i" -lt 600; sleep 0.1
    done
fi
case "$flags" in
    11?) echo 'VEPO_FEEDBACK: obsolete combination' >&2; exit 1 ;;
esac
"""


def exercise(root, binary):
    repo, env, ids = fixture(root, binary)
    plan = dict(target_ref="refs/heads/main", groups=[["a"], ["b"], ["c"]],
                isolate_budget=7, command=["/bin/sh", "-ec", CHECK, "check", str(root)])
    old = ids["a"]

    def verify(body, expected):
        info = body["integration"]
        assert info["publication_eligible"] is False
        assert not info.get("feedback"), info
        row, = info["candidates"]
        assert row["status"] == expected and row["names"] == ["a", "b", "c"], row
        assert row["ids"] == [ids[x] for x in "abc"], row
        assert not row.get("isolation") and "obsolete combination" not in json.dumps(info), info
        if ids["a"] != old:
            assert old not in json.dumps(info), info

    with session(repo, binary, env, plan) as call:
        try:
            verify(call("vepo_read", delta="a", path="a"), "pending")
            until = time.monotonic() + 30
            while not (root / "held").exists():
                if time.monotonic() >= until:
                    raise TimeoutError(call("vepo_status"))
                time.sleep(0.05)
            verify(call("vepo_read", delta="b", path="b"), "pending")
            edit = call("vepo_edit", delta="a", path="a", content="2", expected_delta_id=old)
            assert edit["parent_delta_id"] == old != edit["delta_id"]
            ids["a"] = edit["delta_id"]
            verify(edit, "pending")
        finally:
            (root / "go").touch()

        verify(call("vepo_status", wait_for_integration=True), "passed")
        for name in "abc":
            verify(call("vepo_read", delta=name, path=name), "passed")
        verify(call("vepo_status", wait_for_integration=True), "passed")

    # No A+C or B+C probes for the obsolete combination. Only the replacement
    # runs after the gate, even when every author reads the result again.
    runs = (root / "runs").read_text().splitlines()
    assert runs == ["111", "000", "100", "010", "001", "110", "211"], runs
    # Read after shutdown so the worker has flushed its final evaluation.
    report = json.loads(sp.check_output([binary, "stats", "--repo-only", "--json"],
                                        cwd=repo, env=env, timeout=30))["integration"]
    assert report["by_outcome"] == {"superseded": 1, "passed": 1}, report
    assert report["total"]["samples"] == 2, report
    # The interrupted search returned no report, even though it ran probes.
    assert report["additional_checks"] == report["checks_reused"] == 0, report
    print("Verified superseded isolation stops before the next subset and exposes no stale feedback.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2 or not Path(sys.argv[1]).is_absolute():
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as temp:
        exercise(Path(temp).resolve(), Path(sys.argv[1]).resolve(strict=True))
