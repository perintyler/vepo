"""Rebuild private study inputs in a new directory from two local histories."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_pins(dest, files):
    dest.write_text("".join(f"{digest(f)}  {f}\n" for f in sorted(files)))


def materialize(case, repos, manifest):
    q = json.loads((case / "task.json").read_text())
    name, rev = q["repo"], q["revision"]
    folder = case / "public"
    entry = manifest[case.name]
    if (name, rev) != (entry["repo"], entry["revision"]):
        raise ValueError(f"Unexpected source for {case.name}")
    for rel, expected in entry["files"].items():
        data = subprocess.check_output(
            ["git", "-C", repos[name], "show", rev + ":" + rel]
        )
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Wrong fixture bytes for {rev} {rel}")
        path = folder / rel
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    shutil.copytree(folder, case / "pristine")
    shutil.copytree(folder, case / "gold")
    for patch in case.glob("*.patch"):
        with tempfile.TemporaryDirectory() as td:
            tree = Path(td)
            shutil.copytree(folder, tree, dirs_exist_ok=True)
            subprocess.run(
                ["git", "apply", "--unidiff-zero", "--no-index", patch],
                cwd=tree,
                check=True,
            )
            if patch.stem == "gold":
                shutil.copytree(tree, case / "gold", dirs_exist_ok=True)
            else:
                name = patch.read_text().splitlines()[1].removeprefix("+++ b/")
                shutil.copyfile(tree / name, case / "corrected.py")
    if (case / "repro.py").exists():
        shutil.copyfile(case / "repro.py", case / "gold/repro.py")


def prepare(d, vepo, more, cli):
    if d.exists():
        raise FileExistsError(f"Use a new location for each run: {d}")
    if not cli.is_file():
        raise FileNotFoundError(cli)
    shutil.copytree(HERE / "harness", d)
    manifest = json.loads((d / "sources.json").read_text())
    for base in [d, d / "transfer"]:
        for case in sorted((base / "cases").iterdir()):
            materialize(case, {"vepo": vepo, "more-itertools": more}, manifest)
    shutil.copyfile(d / "grade.py", d / "transfer/grade.py")
    for base in [d / "transfer", d / "streams"]:
        for name in ["run.py", "trial.py", "focused/retrieve.py", "focused/panel.py"]:
            dest = base / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            if not dest.exists():
                shutil.copyfile(d / name, dest)
    shutil.copytree(d / "transfer", d / "replication")
    s = d / "streams"
    subprocess.run([sys.executable, "-IB", s / "make.py"], check=True)
    for base in [d, d / "transfer", d / "replication", s]:
        binary = base / "bin/vepo"
        binary.parent.mkdir()
        shutil.copy2(cli, binary)
        write_pins(binary.parent / "SHA256", [binary])
        inputs = [
            f
            for f in base.rglob("*")
            if f.is_file()
            and f.relative_to(base).parts[0]
            not in ("transfer", "replication", "streams")
        ]
        write_pins(base / ("pinned.sha" if base == s else "frozen.sha"), inputs)
    shutil.copyfile(d / "frozen.sha", d / "focused/frozen.sha")
    shutil.copy2(cli, d / "bin/vepo-reviewed")
    print("Prepared", d)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("dest", "vepo", "more", "cli"):
        parser.add_argument(key, type=Path)
    options = parser.parse_args()
    prepare(*(p.resolve() for p in vars(options).values()))
