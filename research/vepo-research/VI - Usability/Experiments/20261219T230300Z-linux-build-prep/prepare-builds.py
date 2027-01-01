"""Build three pinned replay executables from an exact disposable source checkout."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import zipfile

BASE = "2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c"
ARCHIVE = "57c84741de20d896964a2868362038078d0d5e0eab46f72962479ef9130ef3c3"
PATCHES = {
    "v5": ("integration-v5.patch", "f0a764043a34b2988be143ab4b797d117d5c1a3ed57e0e1b3959b38c943dd7ed"),
    "hook": ("hook-ownership-from-v5.patch", "5eb1fad362498327c34d01764b94c331a74bb057da8174fbd7555a641e0e5545"),
}


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="clean disposable Git checkout at the exact base")
    parser.add_argument("--archive", type=Path, required=True, help="existing portable hook archive")
    parser.add_argument("--output", type=Path, required=True, help="new directory outside the checkout")
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    output = args.output.resolve()

    def git(*command):
        return subprocess.check_output(["git", *command], cwd=source, text=True).strip()

    if Path(git("rev-parse", "--show-toplevel")).resolve() != source or output.is_relative_to(source):
        parser.error("use the disposable checkout root and place build output outside it")
    if git("rev-parse", "HEAD") != BASE or git("status", "--porcelain", "--untracked-files=all"):
        parser.error("the source must start clean at the exact upstream commit")
    if digest(args.archive) != ARCHIVE:
        parser.error("portable hook archive checksum mismatch")

    output.mkdir()
    paths = {}
    with zipfile.ZipFile(args.archive) as archive:
        for variant, (name, expected) in PATCHES.items():
            data = archive.read(name)
            if hashlib.sha256(data).hexdigest() != expected:
                raise ValueError(f"Patch checksum mismatch: {name}")
            path = output / name
            path.write_bytes(data)
            paths[variant] = path

    target = output / "target"
    env = dict(os.environ, CARGO_TARGET_DIR=str(target), CARGO_BUILD_BUILD_DIR=str(target))
    receipt = {"git_base": BASE, "archive_sha256": ARCHIVE,
               "toolchain": {tool: subprocess.check_output([tool, "--version"], cwd=source,
                                                           text=True).strip() for tool in ("cargo", "rustc")},
               "builds": {}}
    for variant in ("pin", "v5", "hook"):
        patch = paths.get(variant)
        if patch:
            subprocess.run(["git", "apply", "--check", patch], cwd=source, check=True)
            subprocess.run(["git", "apply", patch], cwd=source, check=True)
        with (output / f"{variant}.build.log").open("w") as log:
            subprocess.run(["cargo", "build", "--locked", "-p", "vepo-cli", "--bin", "vepo"],
                           cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        binary = output / f"vepo-{variant}"
        (target / "debug" / "vepo").replace(binary)
        version = subprocess.check_output([binary, "--version"], text=True).strip()
        expected = "clean" if variant == "pin" else "dirty"
        if not version.endswith(f" (2bb27f6, {expected})"):
            raise ValueError(f"Unexpected {variant} build identity: {version}")
        receipt["builds"][variant] = {"version": version, "binary_sha256": digest(binary),
                                      "patch_sha256": digest(patch) if patch else None}
        (output / "builds.json").write_text(json.dumps(receipt, indent=2) + "\n")
    if len({record["binary_sha256"] for record in receipt["builds"].values()}) != 3:
        raise ValueError("Replay builds did not produce three distinct executables")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
