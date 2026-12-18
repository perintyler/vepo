"""Populate native dependencies once in a clean, disposable Git benchmark root.

Run python3 seed_git.py /path/to/vepo INSTALLATION. Requires trusted inputs.
Leaves node_modules on disk and sets install input mtimes to the frozen values.
"""
import json
import os
from pathlib import Path
import re
import secrets
import sys

from warm import output, require, validate


def seed(binary, installation):
    require(re.fullmatch("[0-9a-f]{64}", installation), "invalid installation")
    head = output("git", "rev-parse", "HEAD")
    require(Path(".git").is_dir(), "run at Git root")
    output("git", "diff", "--exit-code", head, "--")
    require(not output("git", "ls-files", "--others", "-z", "--exclude=/.vepo/"),
            "expected pristine Git root")
    # Validate the selected image and toolchain before exposing any entries.
    name = "git-seed-" + secrets.token_hex(5)
    output(binary, "new", name, "--base", head)
    output(binary, "run", name, "--no-capture", "--installation", installation, "--", "true")
    image = Path(".vepo/pnpm") / installation
    entries = json.loads((image / "index.json").read_bytes())
    roots = set()
    for rel, _ in entries:
        path = Path(rel)
        require(not path.is_absolute() and ".." not in path.parts, rel)
        root = Path(*path.parts[:path.parts.index("node_modules")+1])
        require(root.resolve() == Path.cwd()/root and not root.exists(), root)
        roots.add(root)
    for root in sorted(roots):
        root.mkdir()
    offsets = {}
    with (image / "packages.bin").open("rb") as payload:
        for rel, member in entries:
            path = Path(rel)
            require(path.parent.resolve() == Path.cwd()/path.parent, rel)
            path.parent.mkdir(parents=True, exist_ok=True)
            if "Link" in member:
                path.symlink_to(member["Link"])
                continue
            meta = member["File"]
            digest = meta["digest"]
            if digest not in offsets:
                offsets[digest] = payload.tell()
                payload.seek(meta["len"], 1)
            end = payload.tell()
            payload.seek(offsets[digest])
            with path.open("xb") as file:
                file.write(payload.read(meta["len"]))
            payload.seek(end)
            path.chmod(0o755 if meta["executable"] else 0o644)
    for path, stamp in json.loads((image / "record.json").read_bytes())["input_times"].items():
        require(not Path(path).is_absolute() and ".." not in Path(path).parts
                and Path(path).resolve() == Path.cwd()/path, path)
        ns = stamp["secs"] * 10**9 + stamp["nanos"]
        os.utime(path, ns=(ns, ns))
    validate(head, installation)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.platform != "linux":
        raise SystemExit(__doc__)
    seed(*sys.argv[1:])
