import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

lab = Path(os.environ["LAB"])
w = Path(os.environ["W"])
data = json.loads((lab / "runs" / os.environ["RUN_ID"] / "ids.json").read_text())
ids = data["ids"]
context = hashlib.sha256(
    (lab / "probe.py").read_bytes()
    + (lab / "held.rs").read_bytes()
    + subprocess.check_output(["rustc", "-vV"])
).hexdigest()
cmd = [
    w / "vepo",
    "experiment",
    ids["bug"],
    ids["noise"],
    "--search",
    "--budget",
    "4",
    "--jobs",
    "2",
    "--context",
    context,
]
for name in ("drop", "exit", "guard", "restore"):
    cmd += ["--repair", ids[name]]
for name, extra in [("history", []), ("resumed", ["--resume", w / "history.json"])]:
    t = time.monotonic()
    r = json.loads(
        subprocess.check_output(
            cmd + extra + ["--", "python3", "-IB", lab / "probe.py", "broad"],
            timeout=360,
        )
    )
    (w / (name + ".json")).write_text(json.dumps(r, indent=2))
    print(
        name,
        round(time.monotonic() - t, 2),
        r["planner"],
        r["diagnosis"],
        [
            (a["check"]["outcome"], a["replay"]["outcome"], a["verified"])
            for a in r["race"]["rows"]
        ],
        flush=True,
    )
    assert r["diagnosis"]["minimal_failures"] == [1] and r["diagnosis"]["complete"]
    assert [a["verified"] for a in r["race"]["rows"]] == [
        False,
        False,
        True,
        True,
    ] and r["race"]["recommended_id"] == ids["guard"]
    if extra:
        assert r["planner"]["executed"] == 0
