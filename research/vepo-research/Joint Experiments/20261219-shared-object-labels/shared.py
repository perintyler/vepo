"""Observe path ambiguity when two source paths share one required object."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261219-r3-labeled-syntax"))
from replay import Fixture, PATHS, descriptors, query, require

SHARED = "const sharedSource = 42;\n"
HEALTHY = ("const leftSource = 101;\n", "const rightSource = ;\n")
VULNERABLE = ((True, True), (True, False), (False, True), (False, False))


def setup(fixture):
    fixture.run("git", "init", "-q", "--template=")
    bases = []
    for pair in VULNERABLE:
        for path, shared, healthy in zip(PATHS, pair, HEALTHY, strict=True):
            (fixture.repo / path).write_text(SHARED if shared else healthy)
        fixture.run("git", "add", *PATHS)
        fixture.run("git", "-c", "commit.gpgsign=false", "commit", "-qm", f"sources {pair}")
        base = fixture.run("git", "rev-parse", "HEAD").strip()
        objects = [fixture.run("git", "rev-parse", f"HEAD:{path}").strip() for path in PATHS]
        bases.append({"base": base, "objects": objects})
    fixture.guard_id = bases[0]["objects"][0]
    fixture.loose_guard = fixture.repo / ".git/objects" / fixture.guard_id[:2] / fixture.guard_id[2:]
    require(fixture.loose_guard.is_file(), fixture.loose_guard)
    require([[obj == fixture.guard_id for obj in row["objects"]] for row in bases]
            == [list(pair) for pair in VULNERABLE], bases)
    fixture.cli("init")
    for index, row in enumerate(bases):
        label = f"guard{index}"
        fixture.cli("new", label, "--author", label, "--base", row["base"])
        row["delta"] = json.loads(fixture.cli("read", label, PATHS[0], "--json"))["delta_id"]
    return bases


def normalized_response(record):
    response = record["response"]
    rows = [{**row, "delta_id": "<selected Delta>"} for row in response["report"]["results"]]
    return {**response, "report": {**response["report"], "results": rows}}


def phase(fixture, bases, *, missing):
    outcomes = []
    stripped_bundles = []
    for expected, row in zip(VULNERABLE, bases, strict=True):
        target = [row["delta"]]
        bundled = fixture.stream([query(target, PATHS)])
        reversed_paths = fixture.stream([query(target, PATHS[::-1])])
        split = fixture.stream([query(target, [path]) for path in PATHS])
        losses = [item["response"]["report"]["results"][0]["status"] == "unavailable"
                  for item in split]
        require(losses == list(expected if missing else (False, False)), (row, split))
        unavailable = missing and any(expected)
        for arm in (bundled, reversed_paths):
            counts = descriptors(arm)
            require(counts["files"] == (0 if unavailable else 2)
                    and counts["unavailable_rows"] == int(unavailable), (counts, arm))
        if unavailable:
            stripped_bundles.extend(normalized_response(record) for record in [*bundled, *reversed_paths])
        outcomes.append({"bundled": bundled, "reversed": reversed_paths, "split": split})
    if missing:
        require(len(stripped_bundles) == 6 and all(row == stripped_bundles[0] for row in stripped_bundles),
                stripped_bundles)
        require(stripped_bundles[0]["parses"] == stripped_bundles[0]["pools_created"] == 0,
                stripped_bundles)
    return outcomes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("expected_sha")
    parser.add_argument("source_revision")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    with binary.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(digest == args.expected_sha, ("binary digest mismatch", digest, args.expected_sha))
    with tempfile.TemporaryDirectory(prefix="vepo-r3-shared-label.") as directory:
        fixture = Fixture(binary, Path(directory))
        bases = setup(fixture)
        identity = {"sha256": digest, "revision": args.source_revision, "version":
                    fixture.run(binary, "--version").strip()}
        before = phase(fixture, bases, missing=False)
        displaced = fixture.scratch / "shared-object"
        fixture.loose_guard.rename(displaced)
        try:
            missing = phase(fixture, bases, missing=True)
        finally:
            displaced.rename(fixture.loose_guard)
        restored = phase(fixture, bases, missing=False)
        require(restored == before, (before, restored))
        result = {"before": before, "missing": missing, "restored": restored, "bases": bases,
                  "binary": identity, "shared_object": fixture.guard_id}
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
