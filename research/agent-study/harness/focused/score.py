"""Only public winners are scored. Match against the original arms on this panel."""

import csv
import json
import random
import statistics
import sys
from pathlib import Path

F = Path(__file__).resolve().parent
D = F.parent
sys.path.insert(0, str(D))
from grade import digest, grade, read, write


def score():
    diag = read(F / "review.json")
    tasks = ["v1", "v2", "m2", "v3", "m3"]
    for line in (F / "frozen.sha").read_text().splitlines():
        h, path = line.split(maxsplit=1)
        assert h == digest(Path(path))
    sessions = set()
    runs = []
    paths = sorted(F.glob("runs/*/*/result.json"))
    random.Random(184).shuffle(paths)
    for p in paths:
        r = read(p)
        d = p.parent
        task = r["task"]
        a = r["arm"]
        events = [json.loads(x) for x in (d / "events.jsonl").read_text().splitlines()]
        tid = events[0]["thread_id"]
        assert tid not in sessions
        sessions.add(tid)
        if a != "M":
            assert r["memory"] == []
        g = d / "grade.json"
        if r["public"]:
            assert digest(d / "submission.py") == r["sha"]
            if not g.exists():
                result = grade(task, d / "submission.py")
                write(g, result)
                print(task, a, result["passed"], flush=True)
            res = read(g)
            assert res["artifact"] == r["sha"] and res["grader"] == digest(
                D / "cases" / task / "held.py"
            )
        else:
            res = {"passed": False, "detail": {}, "grade_s": 0}
        u = r["usage"]
        if u:
            assert u == events[-1]["usage"]
            assert (
                abs(
                    (
                        2 * u["input_tokens"]
                        - 1.9 * u["cached_input_tokens"]
                        + 10 * u["output_tokens"]
                    )
                    / 1e6
                    - r["usd"]
                )
                < 1e-7
            )
        ok = bool(
            res["passed"]
            and (task != "v1" or diag[a])
            and u
            and u["output_tokens"] <= 6400
            and r["usd"] <= 0.35
            and r["wall_s"] <= 300
        )
        runs.append(
            dict(
                task=task,
                arm=a,
                verified=ok,
                public=r["public"],
                usd=r["usd"],
                uncached=(2 * u["input_tokens"] + 10 * u["output_tokens"]) / 1e6
                if u
                else None,
                wall=r["wall_s"],
                grade_s=res["grade_s"],
                speedup=res["detail"].get(
                    "speedup", res["detail"].get("geometric_mean_median_speedup")
                ),
                n=len(r["trials"]),
                tools=sum(
                    x["type"] == "item.started"
                    and x["item"]["type"] == "command_execution"
                    for x in events
                ),
            )
        )
    if len(paths) != 15:
        return
    for t in tasks:
        prompts = [
            (F / "runs" / t / a / "prompt")
            .read_text()
            .split("\nEarlier public trial notes")[0]
            for a in "GVM"
        ]
        assert len(set(prompts)) == 1, t
    for row in csv.DictReader((D / "trials.csv").open()):
        if row["task"] in tasks:
            runs.append(
                dict(
                    task=row["task"],
                    arm=row["arm"],
                    verified=row["verified"] == "True",
                    usd=float(row["usd"]),
                    uncached=float(row["uncached_usd"]),
                    wall=float(row["wall_s"]),
                    grade_s=float(row["grade_s"]),
                    speedup=float(row["speedup"]) if row["speedup"] else None,
                    n=int(row["runs"]),
                )
            )

    def group(rs):
        ok = sum(x["verified"] for x in rs)
        time = sum(x["wall"] for x in rs)
        usd = sum(x["usd"] or 0 for x in rs)
        unc = sum(x["uncached"] or 0 for x in rs)
        missing = sum(x["usd"] is None for x in rs)
        return dict(
            n=len(rs),
            solved=ok,
            missing=missing,
            reported_usd=usd,
            solutions_per_usd=ok / usd if usd and not missing else None,
            uncached_rate=ok / unc if unc and not missing else None,
            solutions_per_h=3600 * ok / time,
            median_s=statistics.median(r["wall"] for r in rs),
            checks=sum(x["n"] for x in rs),
        )

    stats = {a: group([r for r in runs if r["arm"] == a]) for a in "ABCGVM"}
    write(
        F / "summary.json",
        dict(
            arms=stats, observations=sorted(runs, key=lambda r: (r["task"], r["arm"]))
        ),
    )
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    score()
