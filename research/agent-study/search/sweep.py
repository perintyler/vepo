import json
import os
import sys

import setup as s
from reduce import oracle, reduce
from setup import call, clock, lab, save


def sweep():
    f = json.loads((s.out / "fixture.json").read_text())
    os.chdir(s.out / "repo")
    s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
    s.env.update(
        VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
        VEPO_DATA_DIR=str(s.out / "store"),
        VEPO_SKELETON_DIR=str(s.out / "slots"),
    )
    s.base = f["base"]
    results = []
    for shape in ["pair", "one", "two", "three"]:
        for rev in [False, True]:
            xs = f["changes"][::-1] if rev else f["changes"]
            runs = {}
            for policy in ["all", "staged"] if rev else ["staged", "all"]:
                obs = {}
                t = clock()

                def batch(bits, budget):
                    report = json.loads(
                        call(
                            "sweep",
                            "experiment",
                            *[xs[i] for i in bits],
                            "--budget",
                            str(budget),
                            "--jobs",
                            "2",
                            "--",
                            "python3",
                            "-IB",
                            str(lab / "shapes.py"),
                            shape,
                        ).stdout
                    )
                    for row in report["rows"]:
                        m = sum(
                            1 << i for j, i in enumerate(bits) if row["mask"] & (1 << j)
                        )
                        obs.setdefault(m, []).append(row["check"]["outcome"])

                batch(range(5), 32 if policy == "all" else 7)
                if policy == "staged":
                    singles = reduce(5, obs)["certified"]
                    bits = [i for i in range(5) if 1 << i not in singles]
                    if len(bits) > 1:
                        batch(bits, 1 << len(bits))
                runs[policy] = dict(
                    seconds=clock() - t,
                    obs=obs,
                    proof=reduce(5, obs),
                    calls=sum(map(len, obs.values())),
                )
            target = oracle(5, runs["all"]["obs"])
            assert (
                runs["staged"]["proof"]["certified"] == target
                and not runs["all"]["proof"]["unknown"]
            )
            results.append(dict(shape=shape, reverse=rev, **runs))
            print(
                shape,
                rev,
                [(k, v["calls"], round(v["seconds"], 3)) for k, v in runs.items()],
                flush=True,
            )
            save(s.out / "sweep.json", results)


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    sweep()
