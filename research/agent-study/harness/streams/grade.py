"""Grade frozen choices independently. Require identical original and candidate bytes."""

import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import ORDER, S, check_pins, folder, parse, read, sha, write
from policy import evaluate

grader = S / "private/held.py"


def grade(t, f):
    start = time.monotonic()
    p = subprocess.run(
        [sys.executable, "-IB", grader, t, f.resolve()],
        capture_output=True,
        text=True,
        timeout=20,
    )
    data = json.loads(p.stdout.splitlines()[-1])
    assert data["checks"] > 0 and p.returncode == (0 if data["passed"] else 1), (
        t,
        f,
        data,
    )
    return {**data, "artifact": sha(f), "grade_s": time.monotonic() - start}


def controls():
    ref = S.parent / "replication/cases/i3/public/more_itertools"
    records = parse(S / "private/controls.jsonl")
    for t in ORDER:
        base = S / "cases" / t / "public/more_itertools"
        assert all(
            (base / f.name).read_bytes() == f.read_bytes() for f in ref.glob("*.py")
        )
        good = grade(t, base / "more.py")
        assert good["passed"] and any(
            e["function"] == t and e["passed"] and e["checks"] == good["checks"]
            for e in records
        )
        assert any(
            e["function"] == t and not e["passed"] and e["checks"] for e in records
        )


def freeze():
    check_pins()
    path = S / "prior_choices.json"
    assert read(path) == {rep: evaluate(rep) for rep in ["1", "2"]}
    seal = S / "frozen.json"
    files = [
        path,
        grader,
        S / "policy.py",
        S / "measure.py",
        S / "private/controls.jsonl",
        S / "pinned.sha",
        S / "grade.py",
    ]
    files += [
        folder(r, t, a) / "result.json"
        for r in ["1", "2"]
        for t in ORDER
        for a in ["A", "V"]
    ]
    hashes = {str(f.relative_to(S)): sha(f) for f in files}
    if seal.exists():
        assert read(seal) == hashes
    else:
        write(seal, hashes)
    return sha(seal)


def main():
    seal = freeze()
    controls()
    for rep in ["1", "2"]:
        out = S / "verification" / rep
        out.mkdir(exist_ok=True, parents=True)
        for t in ORDER:
            a = folder(rep, t, "A")
            v = folder(rep, t)
            ra = read(a / "result.json")
            rv = read(v / "result.json")
            files = {}
            if ra["public_pass"]:
                assert sha(a / "submission.py") == ra["sha"] and any(
                    x["sha"] == ra["sha"] and x["verdict"] == "pass"
                    for x in ra["trials"]
                )
                files["A"] = a / "submission.py"
            for i, x in enumerate(rv["trials"]):
                assert sha(v / x["file"]) == x["sha"]
                if x["verdict"] == "pass":
                    files[str(i)] = v / x["file"]
            if rv["public"]:
                assert (
                    sha(v / "submission.py")
                    == rv["sha"]
                    == next(x["sha"] for x in rv["trials"] if x["verdict"] == "pass")
                )
            target = out / (t + ".json")
            scores = {k: grade(t, f) for k, f in files.items()}
            if target.exists():
                old = read(target)
                assert old["seal"] == seal and set(old["scores"]) == set(scores)
                for k, row in scores.items():
                    assert all(
                        old["scores"][k][n] == v
                        for n, v in row.items()
                        if n != "grade_s"
                    )
            else:
                write(
                    target,
                    dict(rep=rep, task=t, seal=seal, grader=sha(grader), scores=scores),
                )
            print(
                rep,
                t,
                [
                    (k, "ok" if g["passed"] else g["reason"][:80])
                    for k, g in scores.items()
                ],
                flush=True,
            )


if __name__ == "__main__":
    main()
