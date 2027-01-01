"""Compare native syntax receipt labels across request groupings."""
import argparse
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import tempfile


PATHS = ("case.ts", "guard.ts")
BASE_GUARD = "const uniqueGuard = 2718;\n"


def require(check, detail):
    if not check:
        raise AssertionError(detail)


class Fixture:
    def __init__(self, binary, scratch):
        self.binary = binary
        self.scratch = scratch
        self.repo = scratch / "repo"
        self.repo.mkdir()
        self.env = {
            "PATH": os.environ["PATH"], "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
            "VEPO_DATA_DIR": str(scratch / "events"),
        }

    def run(self, *args, data=None):
        call = subprocess.run(args, cwd=self.repo, env=self.env, input=data,
                              text=True, capture_output=True, timeout=15)
        require(call.returncode == 0, (args[1:], call.returncode, call.stderr, call.stdout))
        return call.stdout

    def cli(self, *args, data=None):
        return self.run(self.binary, *args, data=data)

    def setup(self):
        self.run("git", "init", "-q", "--template=")
        (self.repo / PATHS[0]).write_text("const start = 0;\n")
        (self.repo / PATHS[1]).write_text(BASE_GUARD)
        self.run("git", "add", *PATHS)
        self.run("git", "-c", "commit.gpgsign=false", "commit", "-qm", "source receipt fixture")
        self.cli("init")
        self.guard_id = self.run("git", "rev-parse", "HEAD:" + PATHS[1]).strip()
        self.loose_guard = self.repo / ".git/objects" / self.guard_id[:2] / self.guard_id[2:]
        require(self.loose_guard.is_file(), self.loose_guard)
        self.vulnerable_base = self.run("git", "rev-parse", "HEAD").strip()
        (self.repo / PATHS[1]).write_text("const independentGuard = 3141;\n")
        self.run("git", "add", PATHS[1])
        self.run("git", "-c", "commit.gpgsign=false", "commit", "-qm", "independent guard base")
        self.independent_base = self.run("git", "rev-parse", "HEAD").strip()

    def targets(self, unique):
        targets = []
        for index, (independent, bad) in enumerate(product((False, True), repeat=2)):
            label = f"{'unique' if unique else 'reused'}{index}"
            base = self.independent_base if independent else self.vulnerable_base
            self.cli("new", label, "--author", label, "--base", base)
            seed = json.loads(self.cli("op", "log", "--ref", label, "-l", "1", "--json"))[0]["new_delta_id"]
            suffix = str(index) if unique else ""
            case = f"const choice{suffix} = {';' if bad else '1;'}\n"
            self.cli("edit", label, PATHS[0], "--expected-delta-id", seed, "--stdin", data=case)
            case_leaf = json.loads(self.cli("read", label, PATHS[0], "--json"))
            require(case_leaf["content"] == case, case_leaf)
            guard = "const independentGuard = 3141;\n" if independent else BASE_GUARD
            if unique:
                guard = f"const overlayGuard{suffix} = 3141;\n"
                self.cli("edit", label, PATHS[1], "--expected-delta-id", case_leaf["delta_id"], "--stdin", data=guard)
            leaf = json.loads(self.cli("read", label, PATHS[1], "--json"))
            require(leaf["content"] == guard, leaf)
            targets.append(leaf["delta_id"])
        require(len(set(targets)) == 4, targets)
        return targets

    def stream(self, requests):
        data = "".join(json.dumps(request) + "\n" for request in requests)
        responses = [json.loads(line) for line in self.cli("syntax", "--stream", data=data).splitlines()]
        require(len(responses) == len(requests), (requests, responses))
        for query, response in zip(requests, responses, strict=True):
            outcomes = response["report"]["results"]
            require([row["delta_id"] for row in outcomes] == query["deltas"], (query, outcomes))
            for outcome in outcomes:
                status = outcome["status"]
                if status == "unavailable":
                    require("files" not in outcome and self.guard_id in outcome["error"], outcome)
                    continue
                require(status in {"clean", "parse_error"}, outcome)
                files = outcome["files"]
                require([leaf["path"] for leaf in files] == query["paths"], outcome)
                for leaf in files:
                    require(leaf["language"] == "TypeScript" and len(leaf["digest"]) == 64
                            and leaf["executable"] is False, leaf)
                expected = "parse_error" if any(leaf["issue"] is not None for leaf in files) else "clean"
                require(status == expected, outcome)
        return [{"query": query, "response": response}
                for query, response in zip(requests, responses, strict=True)]


def query(targets, paths):
    return {"deltas": list(targets), "paths": list(paths)}


def descriptors(requests):
    files, unavailable, parses, pools, occurrences = 0, 0, 0, 0, 0
    for item in requests:
        request, response = item["query"], item["response"]
        outcomes = response["report"]["results"]
        files += sum(len(row.get("files", [])) for row in outcomes)
        unavailable += sum(row["status"] == "unavailable" for row in outcomes)
        parses += response["parses"]
        pools += response["pools_created"]
        occurrences += len(request["paths"]) * len(request["deltas"])
    return {"requests": len(requests), "files": files, "unavailable_rows": unavailable,
            "parses": parses, "pools": pools, "requested_path_occurrences": occurrences}


def labels(requests):
    result = {}
    for item in requests:
        for row in item["response"]["report"]["results"]:
            if row["status"] == "unavailable":
                if len(item["query"]["paths"]) == 1:
                    result[row["delta_id"], item["query"]["paths"][0]] = {"unavailable": row["error"]}
            else:
                for leaf in row["files"]:
                    result[row["delta_id"], leaf["path"]] = leaf
    return result


def phase(fixture, targets, missing):
    arms = {
        "isolated": [record for target, path in product(targets, PATHS)
                     for record in fixture.stream([query([target], [path])])],
        "bundled": fixture.stream([query(targets, PATHS)]),
        "reversed": fixture.stream([query(targets, PATHS[::-1])]),
        "split": fixture.stream([query(targets, [path]) for path in PATHS]),
    }
    isolated = labels(arms["isolated"])
    require(len(isolated) == 8 and labels(arms["split"]) == isolated, arms)
    included = targets[2:] if missing else targets
    expected = {(target, path): isolated[target, path] for target, path in product(included, PATHS)}
    require(labels(arms["bundled"]) == labels(arms["reversed"]) == expected, arms)
    for index, target in enumerate(targets):
        leaf = isolated[target, PATHS[0]]
        require((leaf["issue"] is not None) == bool(index % 2), leaf)
        guard = isolated[target, PATHS[1]]
        if missing and index < 2:
            require(set(guard) == {"unavailable"}, guard)
        else:
            require(guard["issue"] is None, guard)
    summary = {name: dict(descriptors(arm), sessions=(8 if name == "isolated" else 1))
               for name, arm in arms.items()}
    return {"arms": arms, "counts": summary}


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
    with tempfile.TemporaryDirectory(prefix="vepo-r3-receipts.") as directory:
        fixture = Fixture(binary, Path(directory))
        identity = {"sha256": digest, "revision": args.source_revision, "version": fixture.run(
            binary, "--version").strip()}
        fixture.setup()
        targets = fixture.targets(unique=False)
        before = phase(fixture, targets, missing=False)
        displaced = fixture.scratch / "guard-object"
        fixture.loose_guard.rename(displaced)
        try:
            missing = phase(fixture, targets, missing=True)
        finally:
            displaced.rename(fixture.loose_guard)
        restored = phase(fixture, targets, missing=False)
        require(restored == before, (before, restored))
        unique = phase(fixture, fixture.targets(unique=True), missing=False)
        metrics = {name: item["counts"] for name, item in
                   {"before": before, "missing": missing, "restored": restored, "unique": unique}.items()}
        for arm in ("bundled", "reversed", "split"):
            require([metrics[stage][arm]["parses"] for stage in ("before", "missing", "restored", "unique")]
                    == [4, 3, 4, 8], (arm, metrics))
        for stage, count in (("before", 8), ("missing", 6), ("restored", 8), ("unique", 8)):
            require(metrics[stage]["isolated"]["parses"] == count, (stage, metrics))
        result = {"binary": identity, "guard_git_object": fixture.guard_id, "before": before,
                  "missing": missing, "restored": restored, "unique": unique}
        with args.output.open("x") as stream:
            json.dump(result, stream, indent=2, sort_keys=True)
            stream.write("\n")
        print(json.dumps(metrics, sort_keys=True))


if __name__ == "__main__":
    main()
