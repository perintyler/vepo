"""Check a set of Deltas with `vepo queue`, then land the accepted ones.

`vepo queue --land` is unavailable: it exits 6 (`VERIFIED_LAND_UNAVAILABLE`) before
running anything, because a queue check cannot establish which source tree it
exercised. The harnesses in this directory that used it call `queue_then_land`
instead, which runs the supported sequence:

  1. `vepo queue --json [--strict] <deltas> -- <cmd>`  reports the accepted set;
  2. `vepo compose <accepted> --as <ref> --fail-on-conflict`  (two or more accepted);
  3. `vepo land <ref> --expected-head <HEAD the queue pinned> --json`  one commit.

The queue check is a diagnostic. The land in step 3 is an ordinary `vepo land`
guarded only by the HEAD pin: nothing attests that the committed tree is the one
the check ran against, so every result carries `publication_verified: False`.
"""

from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

COMPOSED_REF = "queue-landed"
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
    landed_oid: str | None = None
    queue_ms: float = 0.0
    land_ms: float = 0.0  # compose + land (+ dropping the accepted refs when `delete`)
    publication_verified: bool = False

    @property
    def total_ms(self) -> float:
        return self.queue_ms + self.land_ms

    def summary(self) -> dict:
        return {
            "rc": self.rc,
            "stage": self.stage,
            "accepted": self.accepted,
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


def queue_then_land(
    vepo: str | Path,
    deltas: Sequence[str],
    command: Sequence[str],
    repo: Path,
    env: dict | None = None,
    *,
    strict: bool = False,
    delete: bool = False,
    include_new: bool = False,
    message: str = DEFAULT_MESSAGE,
) -> QueueLand:
    """Run `vepo queue` over `deltas` with `command`, then land what it accepted as one commit.

    `strict` refuses a partial accept (queue exit 3, nothing landed). `delete` drops the
    accepted Delta refs after the land, as `queue --land --delete` did. `include_new` passes
    `--include-new` to `vepo land` (needed when a Delta holds files captured from a Slot).
    """
    vepo = str(vepo)
    argv = [vepo, "queue", "--json", *(["--strict"] if strict else []), *deltas, "--", *command]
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
    res.accepted = list(report.get("accepted") or [])
    if rc != 0 or not res.accepted:
        return res

    target = res.accepted[0]
    composed = len(res.accepted) > 1
    if composed:
        target = COMPOSED_REF
        res.stage = "compose"
        rc, _, err, ms = _run([vepo, "compose", *res.accepted, "--as", target, "--fail-on-conflict"], repo, env)
        res.land_ms += ms
        res.stderr += err
        if rc != 0:
            res.rc = rc
            return res

    res.stage = "land"
    land = [vepo, "land", target, "--json", "-m", message]
    if report.get("pinned_head"):
        land += ["--expected-head", report["pinned_head"]]
    if composed or delete:
        land.append("--delete")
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
    if not res.landed_oid:
        res.rc = 1
        res.stderr += "\n[queue_land] `vepo land --json` reported no commit_oid"
        return res
    if composed and delete:
        rc, _, err, ms = _run([vepo, "drop", *res.accepted], repo, env)
        res.land_ms += ms
        res.stderr += err
        res.rc = rc
    return res
