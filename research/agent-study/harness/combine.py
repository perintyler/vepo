"""Read-only paired analysis on two complete held-out panels."""

import csv
import hashlib
import json
import random
import statistics
from pathlib import Path

D = Path(__file__).resolve().parent
arms = "AGVM"
tasks = ["p1", "i1", "p2", "i2", "p3", "i3"]
panels = ["transfer", "replication"]


def read(p):
    return json.loads(p.read_text())


def equal(paths):
    return len({p.read_bytes() for p in paths}) == 1


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ratio(u, v):
    return u / v if v and u is not None else None


def load_trials(records, lab, name):
    for row in csv.DictReader((lab / "trials.csv").open()):
        key = (name, row["task"], row["arm"])
        assert key not in records
        records[key] = dict(
            ok=int(row["verified"] == "True"),
            cost=float(row["usd"]) if row["usd"] else None,
            wall=float(row["seconds"]),
            uncached=float(row["uncached"]) if row["uncached"] else None,
            checks=int(row["checks"]),
            held=row["held"] == "True",
            public=row["public"] == "True",
            grading=float(row["grade_s"]),
            exposures=int(row["prior_notes"]),
            first=float(row["time_to_artifact_s"])
            if row["time_to_artifact_s"]
            else None,
        )


def prepare():
    records = {}
    ids = set()
    for name in panels:
        lab = D / name
        assert len(read(lab / "summary.json")["arms"]) == 4
        for task in tasks:
            for f in (D / "transfer" / "cases" / task).rglob("*"):
                if f.is_file() and "-control.json" not in f.name:
                    assert equal([f, lab / f.relative_to(D / "transfer")]), f
            for arm in arms:
                path = (
                    (lab / "runs/1" if arm == "A" else lab / "focused/runs")
                    / task
                    / arm
                )
                tid = json.loads((path / "events.jsonl").read_text().splitlines()[0])[
                    "thread_id"
                ]
                assert tid not in ids
                ids.add(tid)
                assert (
                    equal(
                        [
                            (
                                D
                                / p
                                / ("runs/1" if arm == "A" else "focused/runs")
                                / task
                                / arm
                                / "prompt"
                            )
                            for p in panels
                        ]
                    )
                    if arm != "M"
                    else True
                )
                if arm in "VM":
                    assert read(path / "settings.json")["cli"] == str(lab / "bin/vepo")
        load_trials(records, lab, name)
    assert len(ids) == len(records) == 48
    assert digest(D / "replication/bin/vepo") == digest(D / "bin/vepo-reviewed")
    return records


def compute(records, panel_names):
    def agg(xs):
        n = len(xs)
        priced = [x for x in xs if x["cost"] is not None]
        ok = sum(x["ok"] for x in xs)
        usd = sum(x["cost"] for x in priced)
        wall = sum(x["wall"] for x in xs)
        ft = [x["first"] for x in xs if x["first"] is not None]
        return dict(
            n=n,
            verified=ok,
            missing=n - len(priced),
            reported_usd=usd,
            per_dollar=ratio(ok, usd) if n == len(priced) else None,
            per_hour=ratio(3600 * ok, wall),
            wall_s=wall,
            median_s=statistics.median(x["wall"] for x in xs),
            median_to_correct_artifact=statistics.median(ft) if ft else None,
            checks=sum(x["checks"] for x in xs),
            observations_received=sum(x["exposures"] for x in xs),
            rejected_public_passes=sum(x["public"] and not x["held"] for x in xs),
            unsolved_s=sum(x["wall"] for x in xs if not x["ok"]),
            grader_s=sum(x["grading"] for x in xs),
        )

    def group(arm, subset):
        return agg([records[n, t, arm] for n in panel_names for t in subset])

    def compare(a, b):
        matched = {
            t: [
                (records[n, t, a], records[n, t, b])
                for n in panel_names
                if records[n, t, a]["cost"] is not None
                and records[n, t, b]["cost"] is not None
            ]
            for t in tasks
        }

        def value(ts, metric):
            xs = [p for t in ts for p in matched[t]]

            def rate(i):
                return ratio(sum(p[i]["ok"] for p in xs), sum(p[i][metric] for p in xs))

            return ratio(rate(0), rate(1))

        rng = random.Random(171)
        draws = [value(rng.choices(tasks, k=len(tasks)), "cost") for _ in range(5000)]
        dist = sorted(x for x in draws if x is not None)
        return dict(
            matched=sum(len(x) for x in matched.values()),
            relative_per_dollar=value(tasks, "cost"),
            uncached=value(tasks, "uncached"),
            per_agent_hour=value(tasks, "wall"),
            resampling_interval=[dist[int(len(dist) * q)] for q in (0.025, 0.975)],
            leave_one_out={
                t: value([x for x in tasks if t != x], "cost") for t in tasks
            },
            exposure_order={
                i: value([t for t in tasks if t.endswith(i)], "cost") for i in "123"
            },
        )

    return dict(
        arms={a: group(a, tasks) for a in arms},
        relative={
            a + "/" + b: compare(a, b) for a, b in ["VA", "MA", "GA", "VG", "MV", "MG"]
        },
        by_category={
            name: {a: group(a, [t for t in tasks if t[1] == str(i)]) for a in arms}
            for i, name in enumerate(["diagnosis", "repair", "optimization"], 1)
        },
    )


if __name__ == "__main__":
    rec = prepare()
    out = {p: compute(rec, [p]) for p in panels}
    out["combined"] = compute(rec, panels)
    (D / "comparison.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out["combined"]["arms"], indent=2))
    for k, v in out.items():
        print(
            k, {r: round(i["relative_per_dollar"], 3) for r, i in v["relative"].items()}
        )
