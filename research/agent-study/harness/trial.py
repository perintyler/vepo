"""Run public checks on complete candidate files without modifying them."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
settings = json.loads((root / ".trial/settings.json").read_text())
target = settings["target"]
start = time.monotonic()
env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "VEPO_"))}
home = root / ".trial"
env.update(
    VEPO_DATA_DIR=str(home / "data"),
    VEPO_SKELETON_DIR=str(home / "pool"),
    VEPO_TRACE_LOG=str(home / "trace.jsonl"),
    PYTHONDONTWRITEBYTECODE="1",
)


def call(*args):
    return subprocess.check_output(
        [settings["cli"], *args], env=env, text=True, timeout=30
    )


def setup():
    def git(*args, input=None):
        return subprocess.check_output(
            ["git", *args],
            cwd=root,
            env=dict(
                env,
                GIT_CONFIG_NOSYSTEM="1",
                GIT_CONFIG_GLOBAL="/dev/null",
                GIT_AUTHOR_NAME="trial",
                GIT_AUTHOR_EMAIL="trial@example.org",
                GIT_COMMITTER_NAME="trial",
                GIT_COMMITTER_EMAIL="trial@example.org",
            ),
            text=True,
            input=input,
        ).strip()

    git("init", "-q", "-b", "main")
    git(
        "add",
        "--",
        *[
            x.name
            for x in root.iterdir()
            if x.name not in (".git", ".trial", "trial.py")
        ],
    )
    git(
        "update-ref",
        "refs/heads/main",
        git("commit-tree", git("write-tree"), input="Immutable source fixture\n"),
    )
    if settings["engine"] == "vepo":
        call("init")


def emit(row):
    row.update(timestamp=time.time(), origin=settings["origin"], call=str(start))
    with open(home / "executions.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row, ensure_ascii=False))


def main():
    if sys.argv[1:] == ["--setup"]:
        return setup()
    files = sys.argv[1:] or [target]
    if not (1 <= len(files) <= 2):
        sys.exit("usage: python3 trial.py [complete_file.py [alternative.py]]")
    paths = [Path(x) for x in files]
    hashes = [hashlib.sha256(x.read_bytes()).hexdigest() for x in paths]
    if len(set(hashes)) != len(files):
        sys.exit("duplicate alternatives")
    cmd = [sys.executable, "-IB", "check.py"]
    if settings["engine"] == "vepo":
        names = []
        for i, p in enumerate(paths):
            name = "p" + str(time.time_ns()) + str(i)
            call("new", name)
            call("edit", name, target, "--file", str(p.resolve()))
            actual = json.loads(call("read", name, target, "--json"))[
                "content"
            ].encode()
            if actual != p.read_bytes():
                sys.exit("Delta mismatch")
            names.append(name)
        report = json.loads(
            call(
                "experiment",
                *names,
                "--jobs",
                "2",
                "--masks",
                ",".join(str(1 << i) for i in range(len(names))),
                "--",
                *cmd,
            )
        )
        (home / (names[0] + ".json")).write_text(json.dumps(report))
        for item in report["rows"]:
            i = item["mask"].bit_length() - 1
            check = item["check"]
            emit(
                dict(
                    file=files[i],
                    sha=hashes[i],
                    verdict=check["outcome"],
                    output=(check.get("stdout") or check.get("reason") or "")[:500],
                    ms=check.get("duration_ms"),
                    batch=names[0],
                    wall=round(time.monotonic() - start, 4),
                )
            )
    else:
        for i, p in enumerate(paths):
            with tempfile.TemporaryDirectory() as td:
                dest = Path(td)
                for f in (
                    subprocess.check_output(["git", "ls-files", "-z"], text=True)
                    .strip("\x00")
                    .split("\x00")
                ):
                    (dest / f).parent.mkdir(exist_ok=True, parents=True)
                    shutil.copyfile(root / f, dest / f)
                shutil.copyfile(p, dest / target)
                t = time.monotonic()
                r = subprocess.run(
                    cmd, cwd=dest, env=env, capture_output=True, text=True, timeout=30
                )
                emit(
                    dict(
                        file=files[i],
                        sha=hashes[i],
                        verdict={0: "pass", 1: "fail"}.get(
                            r.returncode, "inconclusive"
                        ),
                        output=(r.stdout or r.stderr)[:500],
                        ms=round((time.monotonic() - t) * 1000, 1),
                        wall=round(time.monotonic() - start, 4),
                    )
                )


if __name__ == "__main__":
    main()
