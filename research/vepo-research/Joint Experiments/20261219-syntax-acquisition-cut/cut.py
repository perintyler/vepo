"""Check whether two path receipts describe a common acquisition cut."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "20261219-r3-labeled-syntax"))
from replay import Fixture, PATHS, query, require
from warm import SyntaxStream


def run(binary, directory):
    fixture = Fixture(binary, directory)
    fixture.setup()
    fixture.cli("new", "control", "--author", "control")
    target = json.loads(fixture.cli("read", "control", PATHS[0], "--json"))["delta_id"]
    ids = {path: fixture.run("git", "rev-parse", "HEAD:" + path).strip() for path in PATHS}
    require(len(set(ids.values())) == 2, ids)
    loose = {path: fixture.repo / ".git/objects" / obj[:2] / obj[2:] for path, obj in ids.items()}
    parked = {path: directory / (path + ".blob") for path in PATHS}
    require(not (fixture.repo / ".git/objects/info/alternates").exists(), "unexpected alternate store")
    require(not any((fixture.repo / ".git/objects/pack").iterdir()), "unexpected packed store")
    require(all(path.is_file() for path in loose.values()), loose)
    observations = {}

    def visibility():
        return [loose[path].is_file() for path in PATHS]

    def observe(stream, name, asked, present, failure=None):
        before = visibility()
        receipt = stream.ask(query([target], asked))
        after = visibility()
        require(before == after == list(present), (name, before, after, present))
        outcome, = receipt["response"]["report"]["results"]
        require(outcome["delta_id"] == target, (name, outcome))
        if failure is None:
            require(outcome["status"] == "clean" and [leaf["path"] for leaf in outcome["files"]] == list(asked)
                    and all(leaf["issue"] is None for leaf in outcome["files"]), (name, outcome))
        else:
            require(outcome["status"] == "unavailable" and "files" not in outcome
                    and ids[failure] in outcome["error"], (name, outcome))
        observations[name] = {"receipt": receipt, "before": before, "after": after}
        return outcome

    first, second = PATHS
    with SyntaxStream(fixture) as stream:
        baseline = observe(stream, "baseline", PATHS, (True, True))
        repeat = observe(stream, "stable_repeat", PATHS, (True, True))
        require(baseline == repeat, (baseline, repeat))
        loose[second].rename(parked[second])
        try:
            observe(stream, "left_bundle", PATHS, (True, False), failure=second)
            left = observe(stream, "left_path", (first,), (True, False))
            loose[first].rename(parked[first])
            observe(stream, "both_missing", PATHS, (False, False), failure=first)
            observe(stream, "both_missing_reverse", PATHS[::-1], (False, False), failure=second)
            parked[second].rename(loose[second])
            right = observe(stream, "right_path", (second,), (False, True))
            observe(stream, "right_bundle", PATHS, (False, True), failure=first)
        finally:
            for path in PATHS:
                if parked[path].exists():
                    parked[path].rename(loose[path])
        restored = observe(stream, "restored", PATHS, (True, True))
    require(restored == baseline and left["files"] + right["files"] == baseline["files"],
            (baseline, left, right, restored))
    require([item["receipt"]["response"]["parses"] for item in observations.values()] == [2] + [0] * 8,
            observations)
    return {"source_git_objects": ids, "delta": target, "observations": observations}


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
    with tempfile.TemporaryDirectory(prefix="vepo-cut-fixture.") as folder:
        result = run(binary, Path(folder))
    result["binary"] = {"sha256": digest, "revision": args.source_revision}
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
