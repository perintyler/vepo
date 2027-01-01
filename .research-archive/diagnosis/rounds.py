"""Schedule a diagnostic round using trusted, revision-bound JSON records."""

import hashlib
import json
import re
import sys
from fractions import Fraction

from witness import choose


def _pin(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def _binding(revision, context, incidents):
    if not _pin(revision) or not _pin(context):
        raise ValueError("expected full Delta ID and verification context digest")
    if not isinstance(incidents, dict):
        raise ValueError("expected a map of incident IDs to probe IDs")
    for label, probes in incidents.items():
        if not isinstance(label, str) or not label or not isinstance(probes, list) or not probes:
            raise ValueError("expected a named incident and nonempty probe list")
        if not all(isinstance(v, str) and v for v in probes) or len(set(probes)) != len(probes):
            raise ValueError("expected distinct nonempty probe IDs")
    raw = json.dumps(["round-v1", revision, context, incidents], sort_keys=True).encode()
    return hashlib.sha256(raw).hexdigest()


def step(revision, context, incidents, records, strategy="degree"):
    """Return a read-only recommendation. Validate all supplied observations."""
    binding = _binding(revision, context, incidents)
    if strategy not in ("degree", "exact"):
        raise ValueError("unknown strategy")
    vertices = {v for probes in incidents.values() for v in probes}
    seen = {}
    if not isinstance(records, list):
        raise ValueError("expected a list of records")
    for record in records:
        if not isinstance(record, dict) or record.get("binding") != binding:
            raise ValueError("stale observation or changed diagnostic round")
        probe, result = record.get("probe"), record.get("result")
        if not isinstance(probe, str) or probe not in vertices or probe in seen:
            raise ValueError("unknown or repeated probe")
        if result not in ("hit", "miss", "unknown"):
            raise ValueError("invalid result")
        seen[probe] = result

    witnessed = {}
    unresolved = []
    pending = {}
    degrees = {}
    for label, probes in sorted(incidents.items()):
        hits = [v for v in probes if seen.get(v) == "hit"]
        todo = [v for v in probes if v not in seen]
        if hits:
            witnessed[label] = hits
        elif todo:
            pending[label] = todo
            for v in todo:
                degrees[v] = degrees.get(v, 0) + 1
        else:
            unresolved.append(label)

    if strategy == "degree":
        action = min(degrees, key=lambda v: (-degrees[v], v), default=None)
    else:
        if len(degrees) > 15:
            raise ValueError("use degree for more than 15 remaining probes")
        action, _ = choose(
            list(pending.values()), dict.fromkeys(degrees, 1),
            dict.fromkeys(degrees, Fraction(1, 2)), {},
        )
    return dict(binding=binding, next_probe=action, witnessed=witnessed,
                pending=pending, unresolved=unresolved)


if __name__ == "__main__":
    json.dump(step(**json.load(sys.stdin)), sys.stdout, sort_keys=True)
    print()
