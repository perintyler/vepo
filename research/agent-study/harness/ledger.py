"""Recompute the decision for every episode and write a single machine-readable ledger."""

import collections
import csv
import hashlib
import json
from pathlib import Path

D = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lines(p):
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


out = []
events = []
trees = set()
cases = set()
threads = set()
files = set()
for p in sorted(D.rglob("result.json")):
    if "runs" not in p.parts or p.relative_to(D).parts[0] == "streams":
        continue
    r = read(p)
    folder = p.parent
    subdir = folder.relative_to(D)
    label = subdir.parts[0]
    cohort = D / label if label in ("transfer", "replication") else D
    target = cohort / "cases" / r["task"]
    cases.add(target)
    public = read(target / "task.json")
    pinned = public["revision"]
    history = lines(folder / "events.jsonl")
    tid = history[0]["thread_id"]
    assert tid not in threads
    threads.add(tid)
    u = r["usage"]
    assert u == next(
        (e.get("usage") for e in history if e["type"] == "turn.completed"), None
    )
    if u:
        assert (
            abs(
                r["usd"]
                - (
                    u["input_tokens"] * 2
                    - 1.9 * u["cached_input_tokens"]
                    + 10 * u["output_tokens"]
                )
                / 1e6
            )
            < 1e-7
        )
    g = read(folder / "grade.json") if (folder / "grade.json").exists() else None
    content = r.get("sha")
    public_ok = r.get("public", r.get("public_pass"))
    if public_ok:
        assert (
            content == sha(folder / "submission.py") == g["artifact"]
            and g["revision"] == pinned
        )
        assert g["grader"] == sha(target / "held.py")
        assert any(x["sha"] == content and x["verdict"] == "pass" for x in r["trials"])
        files.add((r["task"], content))
    if label == "focused":
        good = next(
            x["verified"]
            for x in read(D / "focused/summary.json")["observations"]
            if x["arm"] == r["arm"] and x["task"] == r["task"]
        )
    else:
        matching = [
            x
            for x in csv.DictReader((cohort / "trials.csv").open())
            if x["arm"] == r["arm"]
            and x["task"] == r["task"]
            and (cohort != D or x["rep"] == r["rep"])
        ]
        assert len(matching) == 1
        good = matching[0]["verified"] == "True"
    if good:
        assert (
            g["passed"]
            and public_ok
            and u
            and r["usd"] <= 0.35
            and u["output_tokens"] <= 6400
        )
    trace = lines(folder / "trace.jsonl")
    for event in trace:
        events.append(
            dict(
                episode=str(subdir),
                command=event["args"][0],
                duration_us=event["duration_us"],
                exit=event["exit_code"],
            )
        )
    if r["arm"] in "BCVM" and r["trials"]:
        assert any(e["args"][0] == "experiment" for e in trace)
    out.append(
        dict(
            episode=str(subdir),
            task=r["task"],
            arm=r["arm"],
            revision=pinned,
            submission=content,
            public=public_ok,
            verified=good,
            usd=r["usd"],
            wall_s=r["wall_s"],
            private_grade_s=g["grade_s"] if g else None,
            checks=len(r["trials"]),
            vepo_operations=len(trace),
            notes=len(r["memory"]),
        )
    )
assert len(threads) == 99 and len(out) == 99
assert files == {
    (x["task"], x["sha"])
    for x in read(D / "replay/summary.json")["rows"]
    if x["verdict"] == "pass"
}
for case in cases:
    for kind in ["pristine", "gold"]:
        ctrl = read(case / (kind + "-control.json"))
        assert ctrl["passed"] == (kind == "gold") and ctrl["grader"] == sha(
            case / "held.py"
        )
for name, data in [("episodes", out), ("telemetry", events)]:
    (D / (name + ".jsonl")).write_text("".join(json.dumps(row) + "\n" for row in data))
counts = dict(
    sessions=len(out),
    metered=sum(x["usd"] is not None for x in out),
    usd_reported=sum(x["usd"] or 0 for x in out),
    public_passes=sum(x["public"] for x in out),
    distinct_artifacts=len(files),
    independently_verified=sum(x["verified"] for x in out),
    vepo_commands=len(events),
    operations=collections.Counter(x["command"] for x in events),
)
print(counts)
(D / "counts.json").write_text(json.dumps(counts, indent=2) + "\n")
