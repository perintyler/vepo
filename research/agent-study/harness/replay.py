"""Replay every distinct submitted file on the reviewing build, after all timed runs.
No run gets held-out credit based on this cache."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

D = Path(__file__).resolve().parent
R = D / "replay"


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def read(f):
    return json.loads(f.read_text())


def write(f, data):
    f.write_text(json.dumps(data, indent=2) + "\n")


def run():
    work = {}
    for b in [D, D / "transfer", D / "replication"]:
        for group in [b / "runs", b / "focused/runs"]:
            for file in sorted(group.rglob("submission.py")):
                trial = read(file.parent / "result.json")
                if not trial.get("public_pass", trial.get("public")):
                    continue
                assert trial["sha"] == digest(file)
                base = b if b.name != "replication" else D / "transfer"
                if base != b:
                    case = Path("cases") / trial["task"]
                    assert all(
                        f.read_bytes() == (base / f.relative_to(b)).read_bytes()
                        for f in (b / case / "public").rglob("*")
                        if f.is_file()
                    )
                work.setdefault((base, trial["task"]), {}).setdefault(
                    digest(file), []
                ).append(file)
    rows = []
    for (b, task), group in work.items():
        base = b / "cases" / task
        target = read(base / "task.json")["target"]
        out = R / task
        out.mkdir(parents=True, exist_ok=True)
        pending = [k for k in group if not (out / (k + ".json")).exists()]
        for idx in range(0, len(pending), 2):
            keys = pending[idx : idx + 2]
            with tempfile.TemporaryDirectory(prefix="checked-replay-") as tmp:
                root = Path(tmp)
                shutil.copytree(base / "public", root, dirs_exist_ok=True)
                shutil.copyfile(D / "trial.py", root / "trial.py")
                h = root / ".trial"
                h.mkdir()
                write(
                    h / "settings.json",
                    dict(
                        engine="vepo",
                        target=target,
                        cli=str(D / "bin/vepo-reviewed"),
                        origin=time.time(),
                    ),
                )
                for args in [["--setup"], [str(group[k][0]) for k in keys]]:
                    subprocess.run(
                        [sys.executable, "-IB", "trial.py", *args],
                        cwd=root,
                        capture_output=True,
                        text=True,
                        check=True,
                        timeout=70,
                    )
                trials = [
                    json.loads(x)
                    for x in (h / "executions.jsonl").read_text().splitlines()
                ]
                assert set(t["sha"] for t in trials) == set(keys)
                for t in trials:
                    report = read(h / (t["batch"] + ".json"))
                    assert report["planner"]["executed"] == len(keys)
                    write(out / (t["sha"] + ".json"), dict(trial=t, report=report))
        for k, files in group.items():
            entry = read(out / (k + ".json"))["trial"]
            rows.append(
                dict(
                    task=task,
                    sha=k,
                    verdict=entry["verdict"],
                    runs=[str(f.parent.relative_to(D)) for f in files],
                )
            )
    write(
        R / "summary.json",
        dict(
            submissions=sum(len(x["runs"]) for x in rows),
            unique=len(rows),
            passed=sum(x["verdict"] == "pass" for x in rows),
            binary=digest(D / "bin/vepo-reviewed"),
            rows=rows,
        ),
    )
    print({k: v for k, v in read(R / "summary.json").items() if k != "rows"})


if __name__ == "__main__":
    run()
