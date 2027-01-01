"""Build the offline image from dependency manifests only, never proposal code."""

import argparse
import subprocess as sp
import tempfile
from pathlib import Path

BASE = "5a6883f9c53973679fff546aab445b7787c48655"
HEAD = "d4249efee820f684c1bb0dd5ee65509628da41e5"
SOURCE = Path(__file__).resolve().parents[3]
IMAGE = "vepo-verification:pr67-v1"
HERE = Path(__file__).resolve().parent


def build(source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, rev in [("before", BASE), ("after", HEAD)]:

            def git(*args):
                return sp.check_output(["git", "-C", source, *args])

            for path in git("ls-tree", "-r", "--name-only", rev).decode().splitlines():
                if path not in ("Cargo.lock", "Cargo.toml") and not (
                    path.startswith("crates/")
                    and path.endswith("/Cargo.toml")
                    and path.count("/") == 2
                ):
                    continue
                dest = root / name / path
                dest.parent.mkdir(exist_ok=True, parents=True)
                dest.write_bytes(git("show", rev + ":" + path))
                if path.startswith("crates/"):
                    src = dest.parent / "src"
                    src.mkdir()
                    (
                        src
                        / ("main.rs" if dest.parent.name == "vepo-cli" else "lib.rs")
                    ).write_text(
                        "fn main() {}" if dest.parent.name == "vepo-cli" else ""
                    )
        sp.run(
            [
                "docker",
                "build",
                "--progress=plain",
                "-t",
                IMAGE,
                "-f",
                HERE / "Dockerfile",
                root,
            ],
            check=True,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, default=SOURCE)
    build(p.parse_args().source)
