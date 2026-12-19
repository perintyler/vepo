import json
import os
import pathlib
import subprocess
import time

w = pathlib.Path(os.environ["W"])
lab = pathlib.Path(os.environ["LAB"])
ids = json.loads((lab / "runs" / os.environ["RUN_ID"] / "ids.json").read_text())["ids"]
cmd = [
    w / "vepo",
    "experiment",
    ids["bug"],
    ids["noise"],
    "--masks",
    "0",
    "--context",
    "planner-profile-v1",
]
for i in range(2):
    prior = w / "sample-input.json"
    args = cmd + (["--resume", prior] if i else []) + ["--", "/usr/bin/true"]
    start = time.monotonic()
    p = subprocess.Popen(args, stdout=subprocess.PIPE)
    if i:
        sample = subprocess.Popen(
            [
                "/usr/bin/sample",
                str(p.pid),
                "5",
                "5",
                "-file",
                str(w / "resume-sample.txt"),
            ]
        )
    data, _ = p.communicate()
    print(i, time.monotonic() - start, json.loads(data)["planner"], flush=True)
    if i:
        sample.wait()
    else:
        prior.write_bytes(data)
