import json
import os
import subprocess as sp
import sys

import setup as s
from reduce import reduce
from setup import call, clock, lab, save


def extra():
    name = s.out.name + "-past"
    call("history", "new", name, "--base", s.old)
    obj = s.read(name)
    assert obj["content"] == sp.check_output(
        ["git", "show", s.old + ":" + s.path], text=True
    )
    p = call(
        "history",
        "run",
        "--no-capture",
        obj["delta_id"],
        "--",
        "python3",
        "-IB",
        str(lab / "probe.py"),
        "screen",
        strict=False,
        meta=dict(actual_base=s.old),
    )
    save(
        s.out / "history.json",
        dict(base=s.old, id=obj["delta_id"], exit=p.returncode, observed=p.stdout),
    )
    assert p.returncode == 1 and "LAB_ASSERT" in p.stdout, (p.stdout, p.stderr)
    fixture = json.loads((s.out / "fixture.json").read_text())
    os.chdir(s.out / "repo")
    s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
    s.env.update(
        VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
        VEPO_DATA_DIR=str(s.out / "store"),
        VEPO_SKELETON_DIR=str(s.out / "slots"),
    )
    s.base = fixture["base"]
    results = []
    for budget in [7, 10, 10, 7]:
        t = clock()
        p = call(
            "native-budget",
            "experiment",
            *fixture["changes"],
            "--budget",
            str(budget),
            "--jobs",
            "2",
            "--",
            "python3",
            "-IB",
            str(lab / "multi.py"),
        )
        r = json.loads(p.stdout)
        obs = {x["mask"]: [x["check"]["outcome"]] for x in r["rows"]}
        results.append(
            dict(
                seconds=clock() - t,
                budget=budget,
                proof=reduce(5, obs),
                order=list(obs),
            )
        )
    save(s.out / "native.json", results)
    print([(r["budget"], r["seconds"], r["proof"]["certified"]) for r in results])
    p = call(
        "blocked",
        "experiment",
        fixture["left"],
        fixture["rollback"],
        "--jobs",
        "2",
        "--budget",
        "4",
        "--",
        "python3",
        "-IB",
        str(lab / "capacity.py"),
        "screen",
    )
    r = json.loads(p.stdout)
    assert any(x["check"].get("reason") == "composition conflict" for x in r["rows"])
    save(s.out / "blocked.json", r)


if __name__ == "__main__":
    s.init(lab / "runs" / sys.argv[1])
    extra()
