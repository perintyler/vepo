"""Replay the same guarded sources through two resident syntax streams."""
import argparse
import hashlib
from itertools import chain
import json
from pathlib import Path
import selectors
import subprocess
import tempfile

from replay import Fixture, PATHS, descriptors, query, require


class SyntaxStream:
    def __init__(self, fixture):
        self.process = subprocess.Popen(
            [fixture.binary, "syntax", "--stream"], cwd=fixture.repo, env=fixture.env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0,
        )
        self.selector = selectors.DefaultSelector()
        self.selector.register(self.process.stdout, selectors.EVENT_READ)

    def __enter__(self):
        return self

    def ask(self, request):
        process = self.process
        process.stdin.write((json.dumps(request) + "\n").encode())
        require(self.selector.select(15), ("syntax response timeout", request))
        line = process.stdout.readline()
        require(line, ("syntax stream ended", request))
        return {"query": request, "response": json.loads(line)}

    def __exit__(self, exc_type, exc, traceback):
        self.selector.close()
        process = self.process
        process.stdin.close()
        if exc_type is not None:
            process.kill()
        try:
            code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise
        finally:
            process.stdout.close()
        if exc_type is None:
            require(code == 0, ("syntax stream exit", code))


def phase(bundle, split, targets):
    return {"bundled": [bundle.ask(query(targets, PATHS))],
            "split": [split.ask(query(targets, [path])) for path in PATHS]}


def normalize(records):
    ids = list(records[0]["query"]["deltas"])
    return [[{**row, "delta_id": ids.index(row["delta_id"])}
             for row in record["response"]["report"]["results"]] for record in records]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("cold", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    cold = json.loads(args.cold.read_bytes())
    with binary.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    require(digest == cold["binary"]["sha256"], ("binary digest mismatch", digest, cold["binary"]))
    with tempfile.TemporaryDirectory(prefix="vepo-r3-warm.") as directory:
        fixture = Fixture(binary, Path(directory))
        fixture.setup()
        require(fixture.guard_id == cold["guard_git_object"], fixture.guard_id)
        targets = fixture.targets(unique=False)
        with SyntaxStream(fixture) as bundle, SyntaxStream(fixture) as split:
            before = phase(bundle, split, targets)
            displaced = fixture.scratch / "guard-object"
            fixture.loose_guard.rename(displaced)
            try:
                missing = phase(bundle, split, targets)
            finally:
                displaced.rename(fixture.loose_guard)
            restored = phase(bundle, split, targets)
        observations = {"before": before, "missing": missing, "restored": restored}
        for stage, arms in observations.items():
            for arm, actual in arms.items():
                counts = descriptors(actual)
                require(counts["parses"] == (4 if stage == "before" else 0), (stage, arm, counts))
                require(counts["pools"] == (1 if stage == "before" else 0), (stage, arm, counts))
                require(normalize(actual) == normalize(cold[stage]["arms"][arm]), (stage, arm, actual))
        require(sum(row["response"]["parses"] for row in chain.from_iterable(before.values())) == 8, before)
    receipt = {"binary": cold["binary"], "cold_sha256": hashlib.sha256(args.cold.read_bytes()).hexdigest(),
               "observations": observations}
    with args.output.open("x") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
