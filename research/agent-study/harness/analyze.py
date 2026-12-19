"""Compute task-paired comparisons from immutable per-agent records."""

import csv
import hashlib
import json
import random
import re
from pathlib import Path
from statistics import median

D = Path(__file__).resolve().parent


def load(p):
    return json.loads(p.read_text())


def save(p, x):
    p.write_text(json.dumps(x, indent=2) + "\n")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def record(p):
    r = load(p)
    out = p.parent
    case = D / "cases" / r["task"]
    grade = load(out / "grade.json")
    a = r["arm"]
    category = r["category"]
    trials = r["trials"]
    if r["sha"]:
        assert (
            grade["grader"] == sha(case / "held.py")
            and grade["artifact"] == sha(out / "submission.py") == r["sha"]
        )
        assert (
            grade["revision"] == r["revision"] == load(case / "task.json")["revision"]
        )
    for label, expected in [("pristine", False), ("gold", True)]:
        c = load(case / (label + "-control.json"))
        assert c["passed"] == expected and c["grader"] == sha(case / "held.py")
    usage = r["usage"]
    cap = bool(
        usage
        and usage["output_tokens"] <= 6400
        and r["usd"] <= 0.35
        and len(trials) <= 6
        and len({x["call"] for x in trials}) <= 3
        and not r["timeout"]
    )
    assess = None
    if category == "diagnosis" and r["answer"]:
        assess = load(D / "diagnosis.json").get((out / "review_id").read_text())
        if assess is None:
            raise ValueError("Review required " + str(p))
    good = bool(
        grade["passed"]
        and r["public_pass"]
        and cap
        and not r["exit"]
        and (category != "diagnosis" or assess)
    )
    valid = [t for t in trials if t["sha"] == r["sha"] and t["verdict"] == "pass"]
    assert bool(valid) == r["public_pass"]
    nonfinal = [t for t in trials if t["sha"] != r["sha"]]
    trace = (
        [json.loads(x) for x in (out / "trace.jsonl").read_text().splitlines()]
        if (out / "trace.jsonl").exists()
        else []
    )
    if a != "A" and trials:
        for t in trials:
            matches = [
                x
                for x in load(out / (t["batch"] + ".json"))["rows"]
                if x["check"]["outcome"] == t["verdict"]
            ]
            assert matches
    if a == "A":
        assert not trace
    calls = {t["call"] for t in trials}
    stale = sum(1 for t in trials if t["verdict"] == "inconclusive")
    evidence = grade["detail"]
    speed = (
        (evidence.get("speedup") or evidence.get("geometric_mean_median_speedup"))
        if isinstance(evidence, dict)
        else None
    )
    u = usage or {}
    if usage:
        assert (
            abs(
                (
                    2 * (u["input_tokens"] - u["cached_input_tokens"])
                    + 0.1 * u["cached_input_tokens"]
                    + 10 * u["output_tokens"]
                )
                / 1e6
                - r["usd"]
            )
            < 1e-7
        )
    outrow = {
        k: r[k]
        for k in (
            "rep",
            "task",
            "arm",
            "category",
            "revision",
            "exit",
            "timeout",
            "setup_s",
            "agent_s",
            "wall_s",
            "usd",
            "uncached_usd",
            "public_pass",
            "sha",
        )
    }
    outrow.update(
        verified=good,
        budget_ok=cap,
        private_pass=grade["passed"],
        manual=assess,
        grade_s=grade["grade_s"],
        time_to_artifact_s=r["time_to_final_check_s"] if good else None,
        speedup=speed,
        runs=len(trials),
        batches=len(calls),
        repeat_runs=len(trials) - len(set(t["sha"] for t in trials)),
        nonfinal_runs=len(nonfinal),
        nonfinal_ms=sum(t["ms"] or 0 for t in nonfinal),
        failed_runs=sum(t["verdict"] == "fail" for t in trials),
        unknown_runs=stale,
        exposures=len(r["memory"]),
        citations=sum(
            bool(re.search(r"\b" + k + r"\b", r["answer"])) for k in r["memory"]
        ),
        vepo_calls=len(trace),
        vepo_s=sum(x["duration_us"] for x in trace) / 1e6,
        experiments=sum(x["args"][0] == "experiment" for x in trace),
        output_tokens=u.get("output_tokens"),
        input_tokens=u.get("input_tokens"),
        cached_tokens=u.get("cached_input_tokens"),
    )
    return outrow


def safe(x, y):
    return x / y if y else None


def med(xs):
    return median(xs) if xs else None


def summary(rows):
    solved = [r for r in rows if r["verified"]]
    missing = sum(r["usd"] is None for r in rows)
    total = sum(r["usd"] or 0 for r in rows)
    wall = sum(r["wall_s"] for r in rows)
    allinput = sum(r["uncached_usd"] or 0 for r in rows)
    o = {
        k: sum(r[k] for r in rows)
        for k in (
            "runs",
            "batches",
            "repeat_runs",
            "nonfinal_runs",
            "nonfinal_ms",
            "failed_runs",
            "unknown_runs",
            "exposures",
            "citations",
            "vepo_calls",
            "vepo_s",
            "experiments",
            "grade_s",
            "setup_s",
        )
    }
    return dict(
        n=len(rows),
        solved=len(solved),
        rate=safe(len(solved), len(rows)),
        missing_usage=missing,
        reported_usd=total,
        solutions_per_dollar=None if missing else safe(len(solved), total),
        solutions_per_uncached_dollar=None if missing else safe(len(solved), allinput),
        agent_wall_s=wall,
        unsolved_s=sum(r["wall_s"] for r in rows if not r["verified"]),
        solutions_per_hour=safe(3600 * len(solved), wall),
        median_artifact_s=med([r["time_to_artifact_s"] for r in solved]),
        median_success_s=med([r["wall_s"] for r in solved]),
        false_green=sum(r["public_pass"] and not r["private_pass"] for r in rows),
        **o,
    )


def compare(rows, a, b):
    pairs = {}
    for row in rows:
        if row["arm"] in [a, b]:
            pairs.setdefault((row["task"], row["rep"]), {})[row["arm"]] = row
    pairs = [
        v
        for v in pairs.values()
        if a in v and b in v and v[a]["usd"] is not None and v[b]["usd"] is not None
    ]
    keys = sorted(set(v[a]["task"] for v in pairs))

    def ratio(pairs, metric):
        def rate(arm):
            return safe(
                sum(v[arm]["verified"] for v in pairs),
                sum(v[arm][metric] for v in pairs),
            )

        return safe(rate(a), rate(b)) if pairs else None

    rng = random.Random(604)
    samples = []
    for _ in range(3000):
        x = ratio(
            [
                v
                for k in rng.choices(keys, k=len(keys))
                for v in pairs
                if v[a]["task"] == k
            ],
            "usd",
        )
        if x is not None:
            samples.append(x)
    samples.sort()
    return dict(
        pairs=len(pairs),
        clusters=len(keys),
        per_dollar=ratio(pairs, "usd"),
        cost_ratio_interval=[samples[int(len(samples) * q)] for q in [0.025, 0.975]]
        if samples
        else None,
        per_uncached_dollar=ratio(pairs, "uncached_usd"),
        per_hour=ratio(pairs, "wall_s"),
        verified_delta=sum(
            int(v[a]["verified"]) - int(v[b]["verified"]) for v in pairs
        ),
    )


def analyze():
    rows = [
        record(p)
        for p in sorted((D / "runs").glob("*/*/*/result.json"))
        if (p.parent / "grade.json").exists()
    ]
    with (D / "trials.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    def stats(s):
        return {a: summary([r for r in s if r["arm"] == a]) for a in "ABC"}

    data = dict(
        all=stats(rows),
        comparisons={a + "/" + b: compare(rows, a, b) for a, b in ["CA", "BA", "CB"]},
        category={
            k: stats([r for r in rows if r["category"] == k])
            for k in ["diagnosis", "repair", "optimization"]
        },
        tasks={
            k: stats([r for r in rows if r["task"] == k])
            for k in sorted(set(r["task"] for r in rows))
        },
        repeats={
            k: stats([r for r in rows if r["rep"] == k])
            for k in sorted(set(r["rep"] for r in rows))
        },
    )
    save(D / "summary.json", data)
    for a, b in data["all"].items():
        print(
            a,
            {
                k: round(v, 3) if isinstance(v, float) else v
                for k, v in b.items()
                if k
                in (
                    "n",
                    "solved",
                    "missing_usage",
                    "reported_usd",
                    "median_artifact_s",
                    "agent_wall_s",
                    "runs",
                    "repeat_runs",
                    "citations",
                    "false_green",
                )
            },
        )
    print(data["comparisons"])


if __name__ == "__main__":
    analyze()
