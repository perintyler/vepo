"""Read the lab-only native trace. Never include paths, arguments or payloads."""

import collections
import json
import math
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent / "telemetry"
ops = collections.defaultdict(list)
outcomes = collections.Counter()
invalid = 0
for line in (root / "vepo.jsonl").read_text().splitlines():
    try:
        r = json.loads(line)
        name = r.get("command") or r.get("tool") or "other"
        if (
            name == "other"
            and r.get("args")
            and r["args"][0]
            in (
                "experiment",
                "review",
                "compare",
                "verify",
                "check",
                "compose",
                "fork",
                "run",
                "diff",
                "replay",
                "conflicts",
                "stats",
            )
        ):
            name = r["args"][0]
        label = (
            name
            if isinstance(name, str) and re.fullmatch(r"[a-z_-]{1,48}", name)
            else "other"
        )
        ops[label].append(r.get("duration_us"))
        outcomes[str(r.get("outcome", "unknown"))] += 1
    except (ValueError, AttributeError):
        invalid += 1


def describe(values):
    ts = sorted(t for t in values if type(t) is int and t >= 0)

    def percentile(q):
        return round(ts[math.ceil(len(ts) * q) - 1] / 1000, 2) if ts else None

    return dict(
        calls=len(values),
        timed=len(ts),
        p50_ms=percentile(0.5),
        p95_ms=percentile(0.95),
    )


print(
    json.dumps(
        dict(
            events=sum(outcomes.values()),
            outcomes=outcomes,
            invalid=invalid,
            operations={k: describe(v) for k, v in ops.items()},
        ),
        indent=2,
    )
)
