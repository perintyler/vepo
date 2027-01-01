"""Stage the four exact build-source arms from the assigned Vepo Slot."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile

BASE = "d6036f206787580a4b0f6d8548b43e1579589ecf"
ARMS = {
    "control": "576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a",
    "algebra": "29da53ff62117d8f94f7ba03e9d71956bffb56854db3e5fbe03763bee1253361",
    "computation": "bd6fce606184d54b647c661d348e6cdb94c5f310d61c1ff5df9134ada2921e51",
    "joined": "cb49a73aa066ec559914accc9984b80bfd8034e177f0ec498fefa37b71655af5",
}
INPUTS = ("Cargo.toml", "Cargo.lock", "README.md", "LICENSE", "crates", "scripts", "vepo.toml")


def command(*argv):
    return subprocess.check_output(argv, timeout=30)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    folder = args.output.resolve()
    folder.mkdir()
    if command("git", "rev-parse", "HEAD").decode().strip() != BASE:
        raise SystemExit("Run the materializer in the assigned Slot on the registered Git base")
    archive = command("git", "archive", BASE, "--", *INPUTS)
    manifest = {"base": BASE, "vepo": command("vepo", "--version").decode().strip(), "arms": {}}
    for arm, revision in ARMS.items():
        tree = folder / arm
        tree.mkdir()
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            source.extractall(tree, filter="data")
        stats = command("vepo", "diff", "--stat", revision).decode().splitlines()
        changed = [match[1] for line in stats
                   if (match := re.fullmatch(r"  (.+?)\s+\| \d+ op\(s\)", line))]
        summary = re.fullmatch(r"(\d+) file\(s\) changed, \d+ op\(s\)", stats[-1].strip())
        if not summary or len(changed) != int(summary[1]):
            raise ValueError((revision, "unrecognized stat output"))
        if any(path.split("/")[0] not in (*INPUTS, "research") for path in changed):
            raise ValueError((revision, "build input outside the registered archive scope"))
        entries = [path for path in changed if path.split("/")[0] in INPUTS]
        for name in entries:
            path = Path(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(name)
            leaf = json.loads(command("vepo", "read", revision, name, "--json"))
            if (leaf["delta_id"], leaf["path"]) != (revision, name):
                raise ValueError((revision, name))
            target = tree / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(leaf["content"].encode())
            target.chmod(0o755 if leaf["executable"] else 0o644)
        manifest["arms"][arm] = {
            "revision": revision,
            "overlay_paths": entries,
            "files": {str(p.relative_to(tree)): {"sha256": digest(p), "executable": bool(p.stat().st_mode & 0o111)}
                      for p in sorted(tree.rglob("*")) if p.is_file()},
        }
        print(arm, revision, len(entries), len(manifest["arms"][arm]["files"]))
    (folder / "sources.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    shutil.copyfile(Path(__file__).with_name("run.py"), folder / "run.py")


if __name__ == "__main__":
    main()
