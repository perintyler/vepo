import json
import sys

import setup as s
from setup import call, lab, save

s.init(lab / "runs" / sys.argv[1])
ids = json.loads((s.out / "ids.json").read_text())["ids"]
strip = [
    "VEPO_SLOT",
    "VEPO_SLOT_DIR",
    "VEPO_LEASE_SOCK",
    "VEPO_BASE_OID",
    "VEPO_DELTA",
    "VEPO_TASK",
    "VEPO_PORT_OFFSET",
]
cmd = ["env"] + [x for k in strip for x in ["-u", k]]
p = call(
    "retry",
    "run",
    "--no-capture",
    ids["guard"],
    "--",
    *cmd,
    "cargo",
    "test",
    "--locked",
    "--offline",
    "-j",
    "1",
    "-p",
    "vepo-cli",
    "--no-fail-fast",
    "--test",
    "e2e",
    "--test",
    "metrics",
    "--test",
    "qa_pipelines",
    strict=False,
)
save(
    s.out / "retry.json",
    dict(
        id=ids["guard"],
        rc=p.returncode,
        tests=[l for l in p.stdout.splitlines() if l.startswith("test ")],
        diagnostics=p.stderr[-750:],
    ),
)
print(p.returncode, p.stdout[-650:], p.stderr[-400:])
