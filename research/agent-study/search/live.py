import json
import os
import sys

import setup as s
from reduce import oracle, reduce
from setup import call, clock, lab, save


def live():
    fixture = json.loads((s.out / "fixture.json").read_text())
    os.chdir(s.out / "repo")
    s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
    s.env.update(
        VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
        VEPO_DATA_DIR=str(s.out / "store"),
        VEPO_SKELETON_DIR=str(s.out / "slots"),
    )
    s.base = fixture["base"]
    xs = fixture["changes"]
    truth = json.loads((s.out / "multi-experiment.json").read_text())
    table = {r["mask"]: [r["check"]["outcome"]] for r in truth["rows"]}
    target = oracle(5, table)
    runs = []
    for turn, mode in enumerate(["linear", "guided", "guided", "linear"]):
        rows = {}
        t = clock()
        events = []

        def ask(m):
            if m in rows:
                return rows[m]
            parts = [d for i, d in enumerate(xs) if m & (1 << i)]
            if len(parts) > 1:
                name = "plan-" + str(turn) + "-" + str(m)
                c = call(
                    "plan",
                    "compose",
                    *parts,
                    "--as",
                    name,
                    "--fail-on-conflict",
                    strict=False,
                )
                if c.returncode:
                    rows[m] = ["unknown"]
                    return rows[m]
                d = json.loads(call("plan", "read", name, "a", "--json").stdout)[
                    "delta_id"
                ]
            else:
                d = parts[0] if parts else s.base
            r = call(
                "plan",
                "run",
                "--no-capture",
                d,
                "--",
                "python3",
                "-IB",
                str(lab / "live_probe.py"),
                strict=False,
                meta=dict(turn=turn, mode=mode, mask=m),
            )
            v = {("PASS", 0): "pass", ("FAIL", 1): "fail"}.get(
                (r.stdout.strip(), r.returncode), "unknown"
            )
            rows[m] = [v]
            events.append(
                dict(
                    mask=m,
                    id=d,
                    result=v,
                    elapsed=clock() - t,
                    certified=reduce(5, rows)["certified"],
                )
            )
            return rows[m]

        ask(0)
        ask(31)
        if mode == "linear":
            cur = 31
            for i in range(5):
                q = cur & ~(1 << i)
                if ask(q) == ["fail"]:
                    cur = q
        else:
            for m in sorted(range(1, 31), key=lambda x: (x.bit_count(), x)):
                if not any(k & m == k and v == ["fail"] for k, v in rows.items()):
                    ask(m)
        elapsed = clock() - t
        assert all(table[k] == v for k, v in rows.items()), rows
        runs.append(
            dict(
                mode=mode,
                total=elapsed,
                events=events,
                proof=reduce(5, rows),
                first=next(e["elapsed"] for e in events if e["certified"]),
                at7=events[6],
                saved=32 - len(rows),
            )
        )
        if mode == "guided":
            assert runs[-1]["proof"]["certified"] == target
    save(s.out / "live.json", runs)
    print([(a["mode"], a["total"], a["first"], a["saved"]) for a in runs])


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    live()
