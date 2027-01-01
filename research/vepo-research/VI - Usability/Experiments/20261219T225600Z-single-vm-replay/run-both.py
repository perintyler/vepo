"""Run the two approved archive formats sequentially with separate receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ARCHIVES = (
    ("v5", "20261219T084235Z-portable-replay-v3.zip",
     "e13fc727b36b3a5d1f1f539d2266a380db022b12f94304636b5a0de3ade9c0c6", 10),
    ("hook", "20261219T092216Z-portable-hook-replay.zip",
     "57c84741de20d896964a2868362038078d0d5e0eab46f72962479ef9130ef3c3", 49),
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unpack(archive, expected, destination):
    if digest(archive) != expected:
        raise ValueError(f"Archive digest mismatch for {archive.name}")
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(destination)
    for line in (destination / "MANIFEST.sha256").read_text().splitlines():
        recorded, member = line.split(maxsplit=1)
        if digest(destination / member) != recorded:
            raise ValueError(f"Member digest mismatch for {member}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("archives", "output", "pin", "v5", "hook", "rg"):
        parser.add_argument(f"--{key}", type=Path, required=True)
    args = parser.parse_args()
    binaries = {key: getattr(args, key).resolve(strict=True) for key in ("pin", "v5", "hook", "rg")}
    hashes = {key: digest(path) for key, path in binaries.items()}
    if len({hashes[key] for key in ("pin", "v5", "hook")}) != 3:
        parser.error("supply the three distinct builds from the archive source revisions")

    with tempfile.TemporaryDirectory(prefix="vepo-single-runner-") as temporary:
        root = Path(temporary)
        for key, archive, sha, _ in ARCHIVES:
            unpack(args.archives / archive, sha, root / key)
        output = args.output.resolve()
        output.mkdir()
        results = []
        for key, archive, sha, expected_cases in ARCHIVES:
            stage = root / key
            command = [sys.executable, "-B", stage / "run.py",
                       "--pin", binaries["pin"], "--candidate", binaries[key]]
            if key == "v5":
                command.extend(["--rg", binaries["rg"]])
            receipt = output / f"{key}.json"
            with receipt.open("w") as stdout, (output / f"{key}.stderr").open("w") as stderr:
                exit_code = subprocess.call(command, cwd=stage, stdout=stdout, stderr=stderr)
            try:
                loaded = json.loads(receipt.read_text())
                summary = loaded["summary"]
                passed = (
                    exit_code == 0
                    and summary == {"passed": expected_cases, "failed": 0}
                    and len(loaded["results"]) == expected_cases
                    and all(row["status"] == "passed" for row in loaded["results"])
                )
            except (ValueError, KeyError, TypeError):
                summary, passed = None, False
            results.append({"stage": key, "archive_sha256": sha, "receipt": receipt.name,
                            "exit_code": exit_code, "summary": summary, "passed": passed})

    report = {"binary_sha256": hashes, "stages": results}
    rendered = json.dumps(report, indent=2) + "\n"
    (output / "summary.json").write_text(rendered)
    print(rendered, end="")
    return 0 if all(item["passed"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
