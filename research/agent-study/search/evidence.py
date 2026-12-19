"""Normalize observations without converting transport success into test success."""

import hashlib
import json
import re
from pathlib import Path


def normalize(root, attempts):
    rows = []

    def add(a, status, **extra):
        files = [Path(x) for x in a["args"] if x.endswith(".py") and Path(x).is_file()]
        if any(x.name in ("probe.py", "cache_probe.py") for x in files):
            files += [files[0].parent / "held.rs", files[0].parent / "probe.py"]
        if any(x.name == "live_probe.py" for x in files):
            files.append(files[0].parent / "multi.py")
        oracle = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
        base = a["base"]
        if a["phase"] == "history":
            base = json.loads((root / "history.json").read_text())["base"]
        rows.append(
            dict(
                run=a["run"],
                operation=a["id"],
                attempt=len(rows) + 1,
                phase=a["phase"],
                base=base,
                tool=a["tool"],
                oracle=oracle,
                status=status,
                operation_seconds=a["seconds"],
                meta=a["meta"],
                **extra,
            )
        )

    for a in attempts:
        out = (root / a["id"]).read_text()
        err = (root / (a["id"] + ".err")).read_text()
        args = a["args"]
        if args[0] == "experiment":
            exp = json.loads(out)
            for r in exp["rows"]:
                c = r["check"]
                tests = [
                    l
                    for l in (c.get("stdout") or "").splitlines()
                    if l.startswith("test ")
                ]
                add(
                    a,
                    c["outcome"],
                    reason=c.get("reason"),
                    mask=r["mask"],
                    candidate=r.get("candidate_id"),
                    inputs=[x["id"] for x in exp["inputs"]],
                    budget=exp["budget"],
                    jobs=exp["jobs"],
                    log=c.get("log_id"),
                    ms=c.get("duration_ms"),
                    tests=tests,
                )
        elif args[0] == "review":
            for r in json.loads(out)["rows"]:
                add(
                    a,
                    r["status"],
                    row=r["row_id"],
                    candidate=r["ordered_input_ids"],
                    tests=r["actual_tests"],
                    ms=r["duration_ms"],
                    cache=r["reuse_source"],
                    command_digest=r["command_digest"],
                )
        elif args[0] == "compare":
            for r in json.loads(out)["matrix"]:
                add(a, r["outcome"], candidate=r["impl_delta_id"], log=r["log_id"])
        elif args[0] == "verify":
            r = json.loads(out)
            add(a, r["verdict"], candidate=r["candidate_delta_id"])
        elif args[0] == "check" or a["phase"] in ("suite", "retry"):
            add(
                a,
                "pass" if a["rc"] == 0 else "gate_failed",
                tests=[l for l in out.splitlines() if l.startswith("test ")],
                candidate=json.loads((root / "ids.json").read_text())["ids"]["guard"],
            )
        elif args[0] == "run":
            parsed = [
                json.loads(l)
                for l in out.splitlines()
                if l.startswith(('{"build"', '{"origin"'))
            ]
            tests = [l for l in out.splitlines() if l.startswith("test ")]
            status = "unknown"
            if a["rc"] == 1 and ("LAB_ASSERT" in out or out.strip() == "FAIL"):
                status = "fail"
            if a["rc"] == 0:
                if a["phase"] == "prime":
                    status = "compiled"
                elif out.strip() == "PASS":
                    status = "pass"
                elif a["phase"].endswith(("-screen", "-full", "-replay")):
                    expected = (
                        ["capacity", "service_floor"]
                        if a["phase"].startswith("control")
                        else ["diagnostic", "held"]
                    )
                    if args[-1] == "screen":
                        expected = expected[:1]
                    if tests == ["test " + k + " ... ok" for k in expected]:
                        status = "pass"
            add(
                a,
                status,
                candidate=args[args.index("--") - 1],
                tests=tests,
                measurements=parsed,
                vepo_ms=dict(re.findall(r"(mount|exec)=(\d+)ms", err)),
            )
        elif args[0] == "compose" and a["rc"] == 2:
            add(a, "conflict", inputs=args[1:3])
    with (root / "observations.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    return len(rows)
