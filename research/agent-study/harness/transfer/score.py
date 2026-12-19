"""Grade complete triplets plus the conventional control, then audit all denominators."""

import csv
import random
import statistics
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import json

from grade import digest, grade, read, write

ARMS = "AGVM"
TASKS = ["i1", "p1", "p2", "i2", "i3", "p3"]


def lines(f):
    return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []


def loc(t, a):
    return (D / "runs" / "1" if a == "A" else D / "focused" / "runs") / t / a


def validate():
    for f in [D / "frozen.sha", D / "bin/SHA256"]:
        for line in f.read_text().splitlines():
            h, name = line.split(maxsplit=1)
            assert digest(Path(name)) == h, name
    for f in ["run.py", "trial.py", "focused/panel.py", "focused/retrieve.py"]:
        assert digest(D / f) == digest(D.parent / f), f


def control(tasks):
    for t in tasks:
        base = D / "cases" / t
        for kind in ["pristine", "gold"]:
            p = base / (kind + "-control.json")
            if not p.exists():
                write(p, grade(t, control=kind))
            res = read(p)
            print(t, kind, res["passed"], res["grade_s"], flush=True)
            assert res["grader"] == digest(base / "held.py") and res["passed"] == (
                kind == "gold"
            ), res


def replay():
    validate()
    answers = {}
    pairs = [(t, a) for t in TASKS for a in ARMS]
    random.Random(396).shuffle(pairs)
    for t, a in pairs:
        out = loc(t, a)
        if not (out / "result.json").exists():
            continue
        row = read(out / "result.json")
        f = out / "submission.py"
        g = out / "grade.json"
        if t.endswith("1") and row["answer"]:
            key = digest(out / "events.jsonl")[:10]
            (out / "review_id").write_text(key)
            answers[key] = dict(task=t, answer=row["answer"])
        if g.exists() or not (D / "cases" / t / "gold-control.json").exists():
            continue
        if f.exists():
            assert row["sha"] == digest(f)
            res = grade(t, f)
            assert res["artifact"] == digest(f)
        else:
            res = dict(passed=False, detail="No eligible candidate", grade_s=0)
        write(g, res)
        print(t, a, res["passed"], res["grade_s"], flush=True)
    write(D / "answers.json", answers)


def score():
    validate()
    records = []
    explanations = read(D / "diagnosis.json")
    tids = set()
    operations = []
    for t in TASKS:
        base = D / "cases" / t
        meta = read(base / "task.json")
        for kind in ["pristine", "gold"]:
            c = read(base / (kind + "-control.json"))
            assert c["grader"] == digest(base / "held.py") and c["passed"] == (
                kind == "gold"
            )
        assert (
            len(
                set(
                    (loc(t, a) / "prompt")
                    .read_text()
                    .split("\nEarlier public trial notes")[0]
                    for a in "GVM"
                )
            )
            == 1
        )
        for a in ARMS:
            out = loc(t, a)
            r = read(out / "result.json")
            g = read(out / "grade.json")
            logs = lines(out / "events.jsonl")
            tid = logs[0]["thread_id"]
            assert tid not in tids
            tids.add(tid)
            if r.get("sha"):
                assert digest(out / "submission.py") == r["sha"] == g["artifact"]
                assert (
                    g["grader"] == digest(base / "held.py")
                    and g["revision"] == meta["revision"]
                )
            u = r["usage"]
            if u:
                assert logs[-1]["usage"] == u
                assert (
                    abs(
                        (
                            u["input_tokens"] * 2
                            - u["cached_input_tokens"] * 1.9
                            + u["output_tokens"] * 10
                        )
                        / 1e6
                        - r["usd"]
                    )
                    < 1e-7
                )
            if a != "M":
                assert not r["memory"]
            for m in r["memory"]:
                assert m[0][0] == t[0] and int(m[0][1]) < int(t[1])
                prev = read(loc(m[0], "M") / "result.json")
                assert (
                    prev["public"]
                    and prev["answer"][:280] == m[1]
                    and m[2] == [[x["verdict"], x["ms"]] for x in prev["trials"]]
                )
            public = r["public_pass" if a == "A" else "public"]
            trials = r["trials"]
            assert lines(out / "executions.jsonl") == trials
            valid = [
                x for x in trials if x["sha"] == r.get("sha") and x["verdict"] == "pass"
            ]
            assert bool(valid) == public
            if t.endswith("1") and r["answer"]:
                manual = explanations[(out / "review_id").read_text()]
            else:
                manual = None
            within = bool(
                u
                and u["output_tokens"] <= 6400
                and r["usd"] <= 0.35
                and r.get("agent_s", r["wall_s"]) <= 300
                and len({x["call"] for x in trials}) <= 3
                and len(trials) <= 6
                and not r.get("exit")
            )
            ok = bool(
                public and within and g["passed"] and (not t.endswith("1") or manual)
            )
            trace = lines(out / "trace.jsonl")
            if a in "VM":
                for x in trials:
                    batch = read(out / (x["batch"] + ".json"))
                    assert [q["check"]["outcome"] for q in batch["rows"]] == [
                        z["verdict"] for z in trials if z["batch"] == x["batch"]
                    ]
            else:
                assert not trace
            for e in trace:
                operations.append(
                    dict(
                        task=t,
                        arm=a,
                        cmd=e["args"][0],
                        us=e["duration_us"],
                        exit=e["exit_code"],
                    )
                )
            evidence = g["detail"] if isinstance(g["detail"], dict) else {}
            speedup = evidence.get(
                "speedup", evidence.get("geometric_mean_median_speedup")
            )
            records.append(
                dict(
                    arm=a,
                    task=t,
                    category=meta["category"],
                    verified=ok,
                    public=public,
                    held=g["passed"],
                    explanation=manual,
                    budget_ok=within,
                    seconds=r["wall_s"],
                    grade_s=g["grade_s"],
                    setup_s=r["setup_s"],
                    time_to_artifact_s=min(
                        (x["timestamp"] - x["origin"] for x in valid), default=None
                    )
                    if ok
                    else None,
                    usd=r["usd"],
                    uncached=(u["input_tokens"] * 2 + u["output_tokens"] * 10) / 1e6
                    if u
                    else None,
                    checks=len(trials),
                    repeats=len(trials) - len(set(x["sha"] for x in trials)),
                    prior_notes=len(r["memory"]),
                    speedup=speedup,
                    commands=sum(
                        e["type"] == "item.started"
                        and e["item"]["type"] == "command_execution"
                        for e in logs
                    ),
                    sha=r.get("sha"),
                )
            )
    with (D / "trials.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=records[0].keys())
        w.writeheader()
        w.writerows(records)
    (D / "operations.jsonl").write_text(
        "".join(json.dumps(e) + "\n" for e in operations)
    )

    def stats(arm, ts=TASKS):
        group = [r for t in ts for r in records if r["arm"] == arm and r["task"] == t]
        good = sum(r["verified"] for r in group)
        missing = sum(r["usd"] is None for r in group)
        tot = lambda k: sum(r[k] or 0 for r in group)
        return dict(
            verified=good,
            n=len(group),
            missing=missing,
            usd=tot("usd"),
            rate=good / tot("usd") if not missing else None,
            uncached=good / tot("uncached") if not missing else None,
            hourly=3600 * good / tot("seconds"),
            elapsed=tot("seconds"),
            median_s=statistics.median(r["seconds"] for r in group),
            grade_s=tot("grade_s"),
            checks=tot("checks"),
            repeats=tot("repeats"),
            exposures=tot("prior_notes"),
            failed_s=sum(r["seconds"] for r in group if not r["verified"]),
            false_green=sum(r["public"] and not r["held"] for r in group),
        )

    arms = {a: stats(a) for a in ARMS}
    comparisons = {}
    for num, den in ["VA", "GA", "VG", "MV", "MA"]:
        rng = random.Random(106)

        def ratio(ts):
            a = stats(num, ts)["rate"]
            b = stats(den, ts)["rate"]
            return a / b if a is not None and b else None

        samples = [ratio(rng.choices(TASKS, k=len(TASKS))) for _ in range(2000)]
        x = sorted(z for z in samples if z is not None)
        comparisons[num + "/" + den] = dict(
            rate=ratio(TASKS),
            interval=[x[int(q * len(x))] for q in (0.025, 0.975)]
            if x and ratio(TASKS) is not None
            else None,
            delta=arms[num]["verified"] - arms[den]["verified"],
        )
    write(
        D / "summary.json",
        dict(
            arms=arms,
            comparisons=comparisons,
            agent_sessions=len(tids),
            operations=len(operations),
        ),
    )
    print(arms, comparisons)


if __name__ == "__main__":
    if "controls" in sys.argv:
        control(sys.argv[2:] or TASKS)
    elif "score" in sys.argv:
        score()
    else:
        replay()
