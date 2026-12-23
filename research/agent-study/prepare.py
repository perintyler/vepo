"""Materialize a fresh study using two local Git histories. Does not launch agents."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_checked(path, data, expected):
    if digest(data) != expected:
        raise ValueError(f"Fixture hash mismatch for {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def materialize(case, repos):
    task = json.loads((case / "task.json").read_text())
    spec = json.loads((case / "fixture.json").read_text())
    public = case / "public"
    for path, expected in spec["blobs"].items():
        blob = task["revision"] + ":" + path
        data = subprocess.check_output(["git", "-C", repos[task["repo"]], "show", blob])
        write_checked(public / path, data, expected)

    # The diagnosis oracle also runs the historical bug and its known fix.
    gold = case / "gold"
    if spec["directory"]:
        shutil.copytree(public, case / "pristine")
        shutil.copytree(public, gold)
    for path, patch in spec["gold"].items():
        original = public / path
        lines = original.read_text().splitlines(keepends=True) if original.exists() else []
        for start, end, replacement in reversed(patch["edits"]):
            lines[start:end] = [replacement]
        target = gold / path if spec["directory"] else gold
        write_checked(target, "".join(lines).encode(), patch["sha256"])


def pin(file, paths):
    file.write_text("".join(f"{digest(p.read_bytes())}  {p}\n" for p in sorted(paths)))


def prepare(dest, binary, repos):
    if dest.is_relative_to(HERE):
        raise ValueError("Choose a new directory outside the study source tree")
    dest.mkdir(parents=True, exist_ok=False)
    for src in HERE.rglob("*"):
        if src.is_file() and (src.suffix in {".py", ".md", ".rs", ".sh"} or
                              src.name in {"task.json", "fixture.json", "run-lab", "controls.jsonl"}):
            target = dest / src.relative_to(HERE)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
    (dest / "telemetry").mkdir()
    (dest / "runs").mkdir()
    root = dest / "controlled"
    transfer = root / "transfer"
    repeat = root / "replication"
    streams = root / "streams"
    for cohort in (root, transfer):
        for f in sorted((cohort / "cases").glob("*/fixture.json")):
            materialize(f.parent, repos)
    shutil.copytree(transfer / "cases", repeat / "cases")
    for f in ("score.py", "panel_run.py"):
        shutil.copyfile(transfer / f, repeat / f)
    for cohort in (dest, root, transfer, repeat, streams):
        (cohort / "bin").mkdir()
        cli = cohort / "bin/vepo"
        shutil.copy2(binary, cli)
        pin(cli.parent / "SHA256", [cli])
        if cohort in (root, dest):
            continue
        for name in ("run.py", "trial.py", "focused/panel.py", "focused/retrieve.py"):
            path = cohort / name
            path.parent.mkdir(exist_ok=True)
            if not path.exists():
                shutil.copyfile(root / name, path)
    shutil.copy2(binary, root / "bin/vepo-reviewed")
    subprocess.run([sys.executable, "-IB", streams / "make.py"], check=True)
    for cohort in (root, root / "focused", transfer, repeat, streams):
        paths = [*cohort.glob("*.py"), *cohort.glob("focused/*.py"), cohort / "PROTOCOL.md"]
        if cohort == streams:
            paths.extend([cohort / "bin/vepo", *cohort.glob("cases/*/task.json"),
                          *cohort.glob("cases/*/public/check.py")])
        pin(cohort / ("pinned.sha" if cohort == streams else "frozen.sha"), paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--vepo-repo", type=Path, required=True)
    parser.add_argument("--more-repo", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    prepare(args.destination.resolve(), args.binary.resolve(),
            {"vepo": args.vepo_repo, "more-itertools": args.more_repo})
