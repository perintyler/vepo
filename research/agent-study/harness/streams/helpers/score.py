import json
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
S = H.parent
sys.path.insert(0, str(S))
from grade import freeze, grade
from measure import folder, parse, read, sha, write
from policy import eligible

seal = freeze()
rows = []
traces = []
task = "intersperse"
baseline = folder("1", task)
lines = (S / "cases" / task / "public/more_itertools/more.py").read_text().splitlines()
insert = (
    "more_itertools/more.py\n"
    + "\n".join(f"{n}: {lines[n - 1]}" for n in range(215, 251))
    + "\n"
)
threads = set()
for rep in range(1, 5):
    for arm in ["short", "wide"]:
        d = H / str(rep) / "runs" / task / arm
        text = (d / "prompt").read_text()
        if arm == "wide":
            assert text.count(insert) == 1
            text = text.replace(insert, "")
        assert text == (baseline / "prompt").read_text()
        events = parse(d / "events.jsonl")
        tid = events[0]["thread_id"]
        assert tid not in threads
        threads.add(tid)
        r = read(d / "result.json")
        u = next((x["usage"] for x in events if x["type"] == "turn.completed"), None)
        assert u == r["usage"] and r["trials"] == parse(d / "executions.jsonl")
        if u:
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
                < 1e-8
            )
        for e in parse(d / "trace.jsonl"):
            traces.append(
                dict(
                    rep=rep,
                    arm=arm,
                    command=e.get("command") or e["args"][0],
                    duration_us=e["duration_us"],
                    outcome=e["outcome"],
                )
            )
        public = r["public"]
        if public:
            assert (
                r["sha"]
                == sha(d / "submission.py")
                == next(x["sha"] for x in r["trials"] if x["verdict"] == "pass")
            )
            g = grade(task, d / "submission.py")
        else:
            g = {}
        rows.append(
            dict(
                rep=rep,
                arm=arm,
                public=public,
                verified=bool(eligible(r) and g.get("passed")),
                usd=r["usd"],
                usage=u,
                wall_s=r["wall_s"],
                prompt_hash=sha(d / "prompt"),
                grade=g,
            )
        )
        print(rep, arm, public, rows[-1]["verified"], r["usd"], g.get("reason"))
result = dict(seal=seal, sessions=rows, commands=len(traces))
write(H / "summary.json", result)
(H / "telemetry.jsonl").write_text("".join(json.dumps(t) + "\n" for t in traces))
for a in ["short", "wide"]:
    group = [x for x in rows if x["arm"] == a]
    print(
        a,
        sum(x["verified"] for x in group),
        sum(x["usd"] or 0 for x in group),
        sum(x["wall_s"] for x in group),
    )
