"""Land only the immutable inputs selected by a successful diagnostic queue.

The queue reports its accepted names and their ordered full Delta IDs. Compose
those IDs without creating a ref, check the IDs actually resolved, then guard
land with the candidate ID, symbolic branch and HEAD. Neither temporary names
nor deletion of the original refs are necessary in these disposable fixtures.

Older binaries without pins cannot safely publish these inputs. No queue result
attests that the resulting commit tree ran the test. publication_verified stays
false even when the guarded land succeeds.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

DELTA_ID = re.compile(r"[0-9a-f]{64}")
GIT_OID = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
DEFAULT_MESSAGE = "Land queue-checked Deltas from vepo"


@dataclass
class QueueLand:
    """Outcome of `queue_then_land`. `rc` is 0 only if the queue passed and the land succeeded
    (or the queue passed with nothing to land, which leaves `landed_oid` as None)."""

    rc: int
    stage: str  # the last step that ran: "queue", "compose" or "land"
    stdout: str  # the queue's JSON report, verbatim
    stderr: str  # stderr of every step that ran
    report: dict = field(default_factory=dict)
    accepted: list = field(default_factory=list)
    accepted_delta_ids: list = field(default_factory=list)
    candidate_id: str | None = None
    landed_oid: str | None = None
    queue_ms: float = 0.0
    land_ms: float = 0.0  # compose + land
    publication_verified: bool = False

    @property
    def total_ms(self) -> float:
        return self.queue_ms + self.land_ms

    def summary(self) -> dict:
        return {
            "rc": self.rc,
            "stage": self.stage,
            "accepted": self.accepted,
            "accepted_delta_ids": self.accepted_delta_ids,
            "candidate_id": self.candidate_id,
            "landed_oid": self.landed_oid,
            "queue_ms": round(self.queue_ms, 1),
            "land_ms": round(self.land_ms, 1),
            "publication_verified": self.publication_verified,
        }


def _run(argv: Sequence[str], repo: Path, env: dict | None) -> tuple[int, str, str, float]:
    t0 = time.perf_counter()
    p = subprocess.run(
        [str(a) for a in argv], cwd=str(repo), env=env if env is not None else os.environ.copy(),
        text=True, capture_output=True,
    )
    return p.returncode, p.stdout, p.stderr, (time.perf_counter() - t0) * 1000.0


def _outcomes_match(report: dict, deltas: Sequence[str], expected: dict[str, int]) -> bool:
    """Require the expected failures and one outcome per requested input."""
    failed = report.get("solo_failed")
    details = report.get("solo_failures")
    conflicts = report.get("incompatible")
    if (not isinstance(failed, list) or not all(isinstance(name, str) for name in failed)
            or set(failed) != set(expected) or not isinstance(details, dict)
            or details.keys() != expected.keys() or not isinstance(conflicts, list)):
        return False
    for name, code in expected.items():
        row = details[name]
        if (type(code) is not int or not isinstance(row, dict)
                or type(row.get("exit_code")) is not int or row["exit_code"] != code):
            return False
    outcomes = report["accepted"] + failed
    for row in conflicts:
        # Only structural conflicts have an explicit null exit code.
        if (not isinstance(row, dict) or not isinstance(row.get("delta"), str)
                or "exit_code" not in row or row["exit_code"] is not None):
            return False
        outcomes.append(row["delta"])
    return len(set(outcomes)) == len(outcomes) == len(deltas) and set(outcomes) == set(deltas)


def queue_then_land(
    vepo: str | Path,
    deltas: Sequence[str],
    command: Sequence[str],
    repo: Path,
    env: dict | None = None,
    *,
    strict: bool = False,
    include_new: bool = False,
    message: str = DEFAULT_MESSAGE,
    jobs: int | None = None,
    expected_pins: dict[str, str] | None = None,
    expected_solo_exits: dict[str, int] | None = None,
) -> QueueLand:
    """Run `vepo queue` over `deltas` with `command`, then land what it accepted as one commit.

    `strict` refuses a partial accept (queue exit 3, nothing landed). `include_new` passes
    `--include-new` to `vepo land` (needed when a Delta holds files captured from a Slot).
    `jobs` limits queue workers. Omit it to use the CLI default.
    `expected_pins` requires the queue to confirm every input, including
    rejections, and the exact ordered subset selected for publication.
    `expected_solo_exits` maps each expected solo failure to its exit code.
    Use an empty map to require no failures. Only structural conflicts are allowed.
    """
    vepo = str(vepo)
    argv = [vepo, "queue", "--json"]
    if strict:
        argv.append("--strict")
    if jobs is not None:
        argv.extend(["--jobs", str(jobs)])
    argv.extend([*deltas, "--", *command])
    rc, out, err, queue_ms = _run(argv, repo, env)
    res = QueueLand(rc=rc, stage="queue", stdout=out, stderr=err, queue_ms=queue_ms)
    try:
        report = json.loads(out)
    except json.JSONDecodeError:
        report = None
    if not isinstance(report, dict):
        res.rc = rc or 1
        res.stderr += f"\n[queue_land] `vepo queue --json` printed no JSON report (exit {rc})"
        return res
    res.report = report
    accepted = report.get("accepted")
    if (not isinstance(accepted, list)
            or not all(isinstance(name, str) and name in deltas for name in accepted)
            or len(set(accepted)) != len(accepted)):
        res.rc = rc or 1
        res.stderr += "\n[queue_land] invalid accepted names"
        return res
    res.accepted = accepted
    if expected_pins is not None:
        selected = set(accepted)
        if (len(expected_pins) != len(deltas) or set(expected_pins) != set(deltas)
                or not all(isinstance(pin, str) and DELTA_ID.fullmatch(pin) for pin in expected_pins.values())
                or accepted != [name for name in deltas if name in selected]
                or report.get("input_delta_ids") != expected_pins
                or report.get("accepted_delta_ids") != [expected_pins[name] for name in accepted]):
            res.rc = rc or 1
            res.stderr += "\n[queue_land] queue pins differ from expected input or accepted Delta IDs"
            return res
    if expected_solo_exits is not None and not _outcomes_match(report, deltas, expected_solo_exits):
        res.rc = rc or 1
        res.stderr += "\n[queue_land] unexpected queue outcomes, refusing to land"
        return res
    if rc != 0 or not accepted:
        return res

    pins = report.get("accepted_delta_ids")
    head = report.get("pinned_head")
    branch = report.get("pinned_branch")
    if (not isinstance(pins, list) or len(pins) != len(accepted)
            or not all(isinstance(pin, str) and DELTA_ID.fullmatch(pin) for pin in pins)
            or not isinstance(head, str) or not GIT_OID.fullmatch(head)
            or not isinstance(branch, str) or not re.fullmatch(r"refs/heads/[^\s\x00]+", branch)):
        res.rc = 1
        res.stderr += "\n[queue_land] missing or invalid accepted_delta_ids, pinned_head or pinned_branch; refusing to land"
        return res
    res.accepted_delta_ids = pins
    target = pins[0]
    if len(pins) > 1:
        res.stage = "compose"
        rc, out, err, ms = _run([vepo, "compose", *pins, "--json", "--fail-on-conflict"], repo, env)
        res.land_ms += ms
        res.stderr += err
        if rc != 0:
            res.rc = rc
            return res
        try:
            candidate = json.loads(out)
        except json.JSONDecodeError:
            candidate = None
        if (not isinstance(candidate, dict) or candidate.get("pinned_delta_ids") != pins
                or candidate.get("base_oid") != head or candidate.get("clean") is not True
                or not isinstance(candidate.get("delta_id"), str)
                or not DELTA_ID.fullmatch(candidate["delta_id"])):
            res.rc = 1
            res.stderr += "\n[queue_land] compose did not confirm a clean candidate for the queued pins"
            return res
        target = candidate["delta_id"]

    res.candidate_id = target
    res.stage = "land"
    land = [vepo, "land", target, "--json", "-m", message,
            "--expected-head", head, "--expected-branch", branch, "--expected-delta-id", target]
    if include_new:
        land.append("--include-new")
    rc, out, err, ms = _run(land, repo, env)
    res.land_ms += ms
    res.stderr += err
    res.rc = rc
    if rc != 0:
        return res
    try:
        res.landed_oid = json.loads(out).get("commit_oid")
    except (json.JSONDecodeError, AttributeError):
        res.landed_oid = None
    if not isinstance(res.landed_oid, str) or not GIT_OID.fullmatch(res.landed_oid):
        res.landed_oid = None
        res.rc = 1
        res.stderr += "\n[queue_land] `vepo land --json` reported no commit_oid"
        return res
    return res
