"""Recheck saved certificates and replay pinned control, historical and repair witnesses."""

import json
import os
import sys
import uuid

import setup as s
from reduce import oracle, reduce, test
from setup import call, lab, save

run = lab / "runs" / sys.argv[1]


def load(name):
    return json.loads((run / (name + ".json")).read_text())


assert run.parent.resolve() == (lab / "runs").resolve()
s.init(run / ("replay-" + uuid.uuid4().hex[:8]))
s.out.mkdir()
assert test()["checked"] == 1010
for k in ["control", "multi", "real"]:
    exp = load(k + "-experiment")
    obs = {r["mask"]: [r["check"]["outcome"]] for r in exp["rows"]}
    n = len(exp["inputs"])
    assert (
        reduce(n, obs)["certified"]
        == oracle(n, obs)
        == load(k + "-root")["proof"]["certified"]
    )
for r in load("sweep"):
    observed = {int(k): v for k, v in r["staged"]["obs"].items()}
    full = {int(k): v for k, v in r["all"]["obs"].items()}
    assert reduce(5, observed)["certified"] == oracle(5, full)
ids = load("ids")
assert s.read(ids["anchor"])["delta_id"] == ids["anchor"]


def run_probe(d, script, mode, status, expected):
    p = call(
        "replay",
        "run",
        "--no-capture",
        d,
        "--",
        "python3",
        "-IB",
        str(lab / script),
        mode,
        strict=False,
    )
    assert p.returncode == status and all(x in p.stdout for x in expected), (
        d,
        p.stdout,
        p.stderr,
    )


for name in ["history", "bug", "guard", "drop", "exit", "restore"]:
    d = load("history")["id"] if name == "history" else ids["ids"][name]
    ok = name in ("guard", "restore")
    run_probe(
        d,
        "probe.py",
        "full",
        0 if ok else 1,
        ["test diagnostic ... ok", "test held ... ok"] if ok else ["LAB_ASSERT"],
    )
f = load("fixture")
s.base = f["base"]
s.env = {k: v for k, v in s.env.items() if not k.startswith(("GIT_", "VEPO_"))}
s.env.update(
    VEPO_TRACE_LOG=str(s.out / "fixture-trace.jsonl"),
    VEPO_DATA_DIR=str(run / "store"),
    VEPO_SKELETON_DIR=str(run / "slots"),
)
os.chdir(run / "repo")
for k in ["bad", "left", "right", "rollback", "both"]:
    ok = k == "both"
    run_probe(
        f[k],
        "capacity.py",
        "full",
        0 if ok else 1,
        ["test capacity ... ok", "test service_floor ... ok"] if ok else ["LAB_ASSERT"],
    )
save(
    s.out / "result.json",
    dict(status="pass", pinned_runs=11, sweep_tables=8, reference_checks=1010),
)
print(s.out, "11 pinned replays passed")
