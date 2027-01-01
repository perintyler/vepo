"""Rebuild the source tree using every first-parent source patch except the proposed culprit."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from history import cases, execute, g, mark


def rebuild(repo, window, omit):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=tmp + "/index")

        def index(*args, data=None):
            return (
                subprocess.run(
                    ["git", "-C", repo, *args],
                    env=env,
                    input=data,
                    stdout=subprocess.PIPE,
                    check=True,
                )
                .stdout.decode()
                .strip()
            )

        index("read-tree", window[0])
        for old, new in zip(window, window[1:]):
            if new == omit:
                continue
            patch = execute(
                "git", "-C", repo, "diff", "--binary", old, new, "--", "src"
            )
            if patch:
                index("apply", "--cached", "--3way", "--whitespace=nowarn", data=patch)
        return index("write-tree")


def probe(root, out):
    for name, (end, *_) in cases.items():
        repo = root / name
        window = g(repo, "rev-list", "--first-parent", "-n", "17", end).splitlines()[
            ::-1
        ]
        assert g(repo, "rev-parse", rebuild(repo, window, None) + ":src") == g(
            repo, "rev-parse", end + ":src"
        )
        results = [
            json.loads(row)
            for row in (out / (name + "-results.jsonl")).read_text().splitlines()
        ]
        for r in results:
            assert r["correct"]
            candidate = rebuild(repo, window, r["first_bad"])
            log = out / f"{name}-{r['trial']}-{r['method']}-omit.jsonl"
            assert not log.exists()
            for _ in range(2):
                assert not mark(repo, name, candidate, log)["bad"]
            print(name, r["trial"], r["method"], candidate, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    probe(*map(Path, sys.argv[1:]))
