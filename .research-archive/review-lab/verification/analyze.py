"""Recompute the decision from a saved run without executing repository code."""

import argparse, json, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from policy import reduce_rows, key
from worker import sha


def analyze(bundle, run):
    plan = json.loads((bundle / "plan.json").read_text())
    pinned = plan.get("decision_components", {})
    if set(pinned) != {
        "policy.py",
        "verify.py",
        "transport.py",
        "analyze.py",
        "audit.py",
    } or any(sha(HERE / name) != digest for name, digest in pinned.items()):
        raise ValueError("decision component drift")
    if sha(HERE / "worker.py") != plan.get("worker") or sha(
        bundle / "probe.py"
    ) != plan.get("oracle"):
        raise ValueError("worker or oracle drift")
    events = [
        json.loads(line) for line in (run / "events.jsonl").read_text().splitlines()
    ]
    phases = {}
    for e in events:
        if e["event"] == "queued":
            if key(e["request"]) != e["id"] or e["id"] in phases:
                raise ValueError("unbound request")
            phases[e["id"]] = "queued"
        elif e["event"] in ("started", "finished"):
            if (
                phases.get(e["id"])
                != {"started": "queued", "finished": "started"}[e["event"]]
            ):
                raise ValueError("out of order")
            phases[e["id"]] = e["event"]
    completed = [e for e in events if e["event"] == "finished"]
    if not completed:
        raise ValueError("no execution evidence")
    rows = []
    ids = collections.Counter(e["id"] for e in completed)
    if any(
        collections.Counter(e["id"] for e in events if e["event"] == phase) != ids
        for phase in ["queued", "started"]
    ):
        raise ValueError("incomplete event history")
    for e in completed:
        file = run / (e["id"] + ".json")
        if sha(file) != e["sha256"]:
            raise ValueError("changed evidence")
        row = json.loads(file.read_text())
        if row["id"] != e["id"]:
            raise ValueError("wrong event")
        rows.append(row)
    decision = reduce_rows(plan, rows)
    summary = json.loads((run / "summary.json").read_text())
    if (
        summary["plan"] != key(plan)
        or events[-1]["event"] != "verdict"
        or any(summary[k] != v or events[-1][k] != v for k, v in decision.items())
    ):
        raise ValueError("recorded decision differs")
    return dict(
        **decision,
        wall_s=summary["wall_s"],
        prepare_ms=plan["prepare_ms"],
        execution=[
            dict(
                role=r["role"],
                attempt=r["attempt"],
                wall_ms=r.get("wall_ms"),
                startup_ms=r.get("startup_ms"),
                error=r.get("error"),
                tests=len(r.get("inventory", [])),
                observed={
                    p["name"]: p["evidence"].get("actual") for p in r.get("probes", [])
                },
            )
            for r in rows
        ],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    p.add_argument("run", type=Path)
    a = p.parse_args()
    print(json.dumps(analyze(a.bundle, a.run), indent=2))
