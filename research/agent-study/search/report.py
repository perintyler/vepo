import collections
import hashlib
import json
import os
import statistics
import subprocess as sp
import sys
from pathlib import Path

lab = Path(os.environ["LAB"])
root = lab / "runs" / sys.argv[1]


def load(name):
    return json.loads((root / (name + ".json")).read_text())


def mean(values):
    return round(statistics.mean(values), 4)


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


attempts = [json.loads(v) for v in (root / "attempts.jsonl").read_text().splitlines()]
phases = collections.defaultdict(list)
for a in attempts:
    phases[a["phase"]].append(a)


def output(a):
    return (root / a["id"]).read_text()


def result(k):
    return json.loads(output(phases[k][-1]))


def race(kind):
    rows = load(kind + "-race")
    out = {}
    for jobs in [1, 2]:
        sample = [r for r in rows if r["jobs"] == jobs]
        candidates = [c for r in sample for c in r["rows"]]
        screened = [c for c in candidates if c["screen"]["status"] == "pass"]
        out[jobs] = dict(
            first=mean(r["first"] for r in sample),
            wall=mean(r["wall"] for r in sample),
            worker_seconds=mean(
                sum(c["finish"] - c["queue"] for c in r["rows"]) for r in sample
            ),
            wins=sum(r["first"] != None for r in sample),
            trials=len(sample),
            screen_pass=len(screened),
            rejected_after_screen=sum(c["held"]["status"] == "fail" for c in screened),
            verified=sum(c["verified"] for c in candidates),
        )
    return out


times = {}
for policy in ["all", "flat", "staged"]:
    rows = [a for a in load("staged") if a["policy"] == policy]
    times[policy] = dict(
        seconds=mean(a["elapsed"] for a in rows),
        calls=rows[0]["calls"],
        duplicates=rows[0]["duplicates"],
        unresolved=rows[0]["unresolved"],
    )
sweep = {}
for shape in ["pair", "one", "two", "three"]:
    rows = [r for r in load("sweep") if r["shape"] == shape]
    sweep[shape] = {
        k: dict(seconds=mean(r[k]["seconds"] for r in rows), calls=rows[0][k]["calls"])
        for k in ["all", "staged"]
    }
live = {}
for mode in ["linear", "guided"]:
    rows = [a for a in load("live") if a["mode"] == mode]
    live[mode] = dict(
        first=mean(a["first"] for a in rows),
        wall=mean(a["total"] for a in rows),
        at7=rows[0]["at7"]["certified"],
        total=len(rows[0]["events"]),
    )
gate = phases["gate"]
review = result("review")
from evidence import normalize

observations = normalize(root, attempts)
metrics = []
for a in attempts:
    if (
        a["phase"] in ["real-screen", "real-full", "real-replay", "history"]
        and a["args"][0] == "run"
    ):
        for line in output(a).splitlines():
            if line.startswith('{"build"'):
                metrics.append(dict(id=a["id"], **json.loads(line)))
summary = dict(
    observations=observations,
    run=root.name,
    tool=attempts[0]["tool"],
    base=load("ids")["base"],
    oracle_hashes={p.name: sha(p) for p in [*lab.glob("*.py"), lab / "held.rs"]},
    rustc=sp.check_output(["rustc", "-V"], text=True).strip(),
    python=sys.version,
    cache="fresh rustc output per probe, host caches uncontrolled",
    gate=(
        [gate[-1]["rc"], gate[-1]["seconds"], output(gate[-1])[-450:]] if gate else None
    ),
    validation=load("validation")["checked"],
    roots={k: load(k + "-root")["proof"] for k in ["real", "control", "multi"]},
    live=live,
    batches=times,
    sweep=sweep,
    races={k: race(k) for k in ["real", "control"]},
    review=review["repairs"],
    peak_child_rss_bytes=max(a["peak_child_rss"] for a in attempts),
    commands=len(attempts),
    trace_events={
        p.name: len(p.read_text().splitlines()) for p in root.glob("*trace.jsonl")
    },
    phase_seconds_summed={
        k: round(sum(a["seconds"] for a in rows), 4) for k, rows in phases.items()
    },
    probe_times=metrics,
)
cached = load("cache")
summary["cache_trial"] = {"prime": cached["prime"]}
for mode in ["cold", "warm"]:
    subset = [r for r in cached["trials"] if r["policy"] == mode]
    summary["cache_trial"][mode] = dict(
        first=mean(r["first"] for r in subset), wall=mean(r["wall"] for r in subset)
    )
summary["gate_tests"] = [
    l
    for l in output(gate[-1]).splitlines()
    if l.startswith("test ") and not l.startswith("test result:")
]
suite = load("suite")
summary["suite"] = {
    "rc": suite["rc"],
    "passed": sum(x.endswith(" ... ok") for x in suite["tests"]),
    "failures": [x for x in suite["tests"] if x.endswith(" ... FAILED")],
}
retry = load("retry")
failed = [x.removesuffix(" ... FAILED") for x in summary["suite"]["failures"]]
summary["retry"] = dict(
    rc=retry["rc"],
    passed=sum(x.endswith(" ... ok") for x in retry["tests"]),
    unresolved=[x for x in failed if x + " ... ok" not in retry["tests"]],
)
summary["agent_effort"] = {
    "model": "gpt-6-luna",
    "reasoning": "low",
    "tasks": ["independent exhaustive oracle", "held-out Rust assertions"],
    "tokens": None,
    "cost": None,
}
summary["fallback"] = [
    "Git history and fixture plumbing",
    "Python controller and certificate reduction",
    "Standalone rustc probe with plain-text inputs",
    "Outer sandbox disabled for separate offline Cargo suite",
]
summary["cache"] = (
    "fresh per probe except explicit per-run cache trial, host caches uncontrolled"
)
(root / "summary.json").write_text(json.dumps(summary, indent=2))
print(
    json.dumps(
        {
            k: summary[k]
            for k in [
                "gate",
                "live",
                "batches",
                "sweep",
                "races",
                "commands",
                "trace_events",
                "cache_trial",
                "suite",
                "retry",
            ]
        },
        indent=2,
    )
)
assert result("joint")["verdict"] == result("verify")["verdict"] == "passed"
assert [x["outcome"] for x in result("compare")["matrix"]] == ["nonzero_exit", "pass"]
assert [x["verified_on_clean_replay"] for x in review["repairs"]] == [True, False]
assert any(
    "missing_file_diagnostic_depends_on_observed_tests ... ok" in l
    for l in suite["tests"]
)
if summary["retry"]["rc"] or summary["retry"]["unresolved"]:
    print("Some CLI tests remain unresolved. Inspect retry.json.", file=sys.stderr)
    sys.exit(1)
if gate[-1]["rc"] or summary["suite"]["rc"]:
    print(
        "A gate failed. Inspect summary.json for initial failures and isolated reruns.",
        file=sys.stderr,
    )
    sys.exit(1)
