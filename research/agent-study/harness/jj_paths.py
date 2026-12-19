import json
import subprocess
import tempfile
from pathlib import Path

for mode in ["plain", "file", "root-file"]:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)

        def run(*args):
            return subprocess.run(
                [
                    "jj",
                    "--color",
                    "never",
                    "--config",
                    'user.name="Fixture"',
                    "--config",
                    'user.email="fixture@example.invalid"',
                    *args,
                ],
                cwd=d,
                capture_output=True,
                text=True,
                check=True,
            ).stdout

        run("git", "init", ".")
        edits = ["src/example.py", "file with spaces.txt"]
        other = ["test data/cr-lf.txt", "another fixture"]
        for f in edits + other:
            (d / f).parent.mkdir(exist_ok=True)
            (d / f).write_text("abc\n")
        run("new")
        for f in edits:
            (d / f).write_text("updated\n")
        for f in other:
            (d / f).write_bytes(b"abc\r\n")
        paths = (
            edits
            if mode == "plain"
            else ["file:" + f for f in edits]
            if mode == "file"
            else ["root-file:" + json.dumps(f) for f in edits]
        )
        try:
            run("commit", "-m", "record", "--", *paths)
            changed = run("diff", "--summary", "-r", "@-").splitlines()
            remaining = run("diff", "--summary").splitlines()
            print(
                mode,
                paths,
                changed,
                remaining,
                sorted(changed) == sorted("M " + f for f in edits)
                and sorted(remaining) == sorted("M " + f for f in other),
            )
        except subprocess.CalledProcessError as e:
            print(mode, e.stderr)
