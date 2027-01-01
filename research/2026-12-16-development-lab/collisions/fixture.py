"""Constructed one-job queue. Discrete time, stable job ID, first two ACKs lost."""
import json
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = ("backoff", "near")
JITTER = tuple(product((0, 1), repeat=2))


def changes(branch):
    return {p.name: json.loads(p.read_text()) for p in (ROOT / branch).glob("*.json")}


def config(*branches):
    files = changes("base")
    touched = set()
    for branch in branches:
        edits = changes(branch)
        assert edits and edits.keys() <= files.keys() and touched.isdisjoint(edits)
        touched.update(edits)
        files.update(edits)
    return files["sender.json"]["retry_gaps"], files["receiver.json"]["keep_ticks"]


def send(gaps, jitter):
    assert len(gaps) == len(jitter) == 2
    attempts = [0]
    for wait, extra in zip(gaps, jitter):
        attempts.append(attempts[-1] + wait + extra)
    return attempts


def receive(keep, arrivals):
    """Expire records before processing arrivals. Reads do not renew retention."""
    seen = {}
    accepted = []
    for tick in range(max(arrivals) + 1):
        for job in list(seen):
            seen[job] -= 1
            if seen[job] == 0:
                del seen[job]
        for _ in range(arrivals.count(tick)):
            if "job" not in seen:
                seen["job"] = keep
                accepted.append(tick)
    return accepted
