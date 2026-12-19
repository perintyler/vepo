"""Grade fresh transplants. Only final submissions can be considered for credit."""

import hashlib
import json
import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

D = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(p, x):
    p.write_text(json.dumps(x, indent=2) + "\n")


def grade(task, submission=None, control=None):
    base = D / "cases" / task
    meta = read(base / "task.json")
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="independent-replay-") as t:
        dest = Path(t) / "project"
        shutil.copytree(base / "public", dest)
        target = dest / meta["target"]
        if control == "gold":
            submission = base / "gold"
            if submission.is_dir():
                submission = submission / meta["target"]
        if submission:
            shutil.copyfile(submission, target)
        run = subprocess.run(
            [sys.executable, "-IB", base / "held.py", dest],
            cwd=t,
            capture_output=True,
            text=True,
            timeout=180,
        )
        evidence = json.loads(run.stdout.strip().splitlines()[-1])
        ok = evidence.get("pass", evidence.get("passed"))
        assert type(ok) is bool and (run.returncode == 0) == ok, run
        return dict(
            passed=ok,
            grade_s=time.monotonic() - start,
            grader=digest(base / "held.py"),
            revision=meta["revision"],
            artifact=digest(target) if target.exists() else None,
            detail=evidence,
        )


def controls():
    for base in sorted((D / "cases").glob("[mvip][123]")):
        name = base.name
        for label in ["pristine", "gold"]:
            value = grade(name, control=label)
            print(name, label, value["passed"], round(value["grade_s"], 2), flush=True)
            write(base / (label + "-control.json"), value)
            assert value["passed"] == (label == "gold"), value


def actual(pattern):
    candidates = sorted((D / "runs").glob(pattern + "/result.json"))
    random.Random(154).shuffle(candidates)
    summaries = []
    for path in candidates:
        row = read(path)
        folder = path.parent
        if row["category"] == "diagnosis" and row["answer"]:
            key = hashlib.sha256(
                (
                    str(path.relative_to(D)) + row["sha"]
                    if row["sha"]
                    else row["answer"]
                ).encode()
            ).hexdigest()[:10]
            summaries.append(dict(key=key, task=row["task"], answer=row["answer"]))
            (folder / "review_id").write_text(key)
        if (folder / "grade.json").exists():
            continue
        if not row["sha"]:
            res = {"passed": False, "grade_s": 0, "detail": "No submission"}
        else:
            assert row["sha"] == digest(folder / "submission.py")
            res = grade(row["task"], folder / "submission.py")
            assert res["artifact"] == row["sha"]
        write(folder / "grade.json", res)
        print(
            str(folder.relative_to(D)),
            res["passed"],
            round(res["grade_s"], 2),
            flush=True,
        )
    summaries.sort(key=lambda x: x["key"])
    write(D / "answers.json", summaries)


if __name__ == "__main__":
    if "--controls" in sys.argv:
        controls()
    else:
        actual("*/*/*")
