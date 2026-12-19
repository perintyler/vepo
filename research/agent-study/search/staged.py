import json
import os
import sys

import setup as s
from reduce import reduce
from setup import call, clock, lab, save


def staged():
    f = json.loads((s.out / "fixture.json").read_text())
    os.chdir(s.out / "repo")
    s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
    s.env.update(
        VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
        VEPO_DATA_DIR=str(s.out / "store"),
        VEPO_SKELETON_DIR=str(s.out / "slots"),
    )
    s.base = f["base"]
    xs = f["changes"]
    n = len(xs)
    runs = []
    for policy in ["flat", "staged", "all", "all", "staged", "flat"]:
        seen = {}
        phases = []
        start = clock()

        def batch(bits, budget):
            if not bits:
                return
            r = json.loads(
                call(
                    "batch-" + policy,
                    "experiment",
                    *[xs[i] for i in bits],
                    "--budget",
                    str(budget),
                    "--jobs",
                    "2",
                    "--",
                    "python3",
                    "-IB",
                    str(lab / "multi.py"),
                ).stdout
            )
            assert [x["id"] for x in r["inputs"]] == [xs[i] for i in bits]
            for row in r["rows"]:
                m = sum(1 << i for j, i in enumerate(bits) if row["mask"] & (1 << j))
                seen.setdefault(m, []).append(row["check"]["outcome"])
            phases.append(
                dict(
                    elapsed=clock() - start,
                    bits=bits,
                    certified=reduce(n, seen)["certified"],
                )
            )

        batch(list(range(n)), {"all": 32, "flat": 15, "staged": 7}[policy])
        if policy == "staged":
            remaining = [i for i in range(n) if 1 << i not in phases[0]["certified"]]
            batch(remaining, 8)
        proof = reduce(n, seen)
        unresolved = [
            m
            for m in proof["untested"] + proof["unknown"]
            if not any(k & m == k for k in proof["certified"])
        ]
        calls = sum(map(len, seen.values()))
        runs.append(
            dict(
                policy=policy,
                elapsed=clock() - start,
                phases=phases,
                proof=proof,
                observations=seen,
                unresolved=unresolved,
                calls=calls,
                duplicates=calls - len(seen),
            )
        )
        print(policy, phases[-1], unresolved, flush=True)
    save(s.out / "staged.json", runs)
    assert all(
        a["proof"]["certified"] == [3, 4, 8] and not a["unresolved"]
        for a in runs
        if a["policy"] != "flat"
    )


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    staged()
