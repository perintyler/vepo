#!/usr/bin/env python3
"""Independently check Vepo compose laws using a temporary Git fixture."""
import argparse
from collections import defaultdict, deque
from contextlib import closing
import hashlib
import itertools
import json
import os
from pathlib import Path
import sqlite3
import subprocess
from tempfile import TemporaryDirectory


SOURCE_REVISION = "d6036f206787580a4b0f6d8548b43e1579589ecf"
CONTROL_SHA256 = "d00054ad51a13d5b6c67d2bfcbfa8ccfbe32c27deeac6ac45dbe37caaa7c99c5"


class Fixture:
    def __init__(self, directory, binary):
        self.directory = directory
        self.binary = binary
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith(("GIT_", "VEPO_"))
        }
        self.env.update(
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",
            GIT_COMMITTER_DATE="2000-01-01T00:00:00Z",
        )
        self.git("init", "-q", "--template=", "--object-format=sha1")
        self.git("config", "user.name", "Audit Fixture")
        self.git("config", "user.email", "audit@example.invalid")
        self.git("config", "core.filemode", "true")
        baseline = {
            "coordinate.txt": "base\n",
            "config.ts": "const settings={east:1,west:2};\n",
            "run.sh": "#!/bin/sh\necho base\n",
            "nested/seed.txt": "keep\n",
            "vepo.toml": 'merge_fallback = "off"\n',
        }
        for name, data in baseline.items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data.encode("utf-8"))
        (directory / "run.sh").chmod(0o755)
        (directory / "old-link").symlink_to("run.sh")
        (directory / "keep-link").symlink_to("run.sh")
        self.git("add", ".")
        self.git("commit", "-qm", "Algebra audit fixtures")
        self.base = self.git("rev-parse", "HEAD").stdout.strip()
        self.vepo("init")
        self.export_index = 0
        self.start_status = self.tracked_status()

    def run(self, *args, content=None):
        result = subprocess.run(
            args, cwd=self.directory, env=self.env, encoding="utf-8",
            errors="strict", capture_output=True, timeout=30, input=content, check=False,
        )
        assert result.returncode == 0, (args, result.returncode, result.stdout, result.stderr)
        return result

    def git(self, *args):
        return self.run("git", *args)

    def vepo(self, *args, **kwargs):
        return self.run(str(self.binary), *args, **kwargs).stdout

    def head(self, ref):
        record, = json.loads(self.vepo("op", "log", "--ref", ref, "-l", "1", "--json"))
        return record["new_delta_id"]

    def new(self, ref):
        self.vepo("new", ref)
        return self.head(ref)

    def fork(self, parent, ref):
        self.vepo("fork", parent, ref)
        assert self.head(ref) == parent, (parent, ref)

    def replace(self, ref, path, content):
        self.vepo(
            "edit", ref, path, "--expected-delta-id", self.head(ref), "--stdin",
            content=content,
        )
        return self.head(ref)

    def join(self, ref, *revisions, clean=True):
        self.vepo("compose", *revisions, "--as", ref)
        delta_id = self.head(ref)
        assert (self.conflicts(delta_id) == []) == clean, ref
        return delta_id

    def conflicts(self, revision):
        return json.loads(self.vepo("conflicts", revision, "--json"))

    def read(self, revision, path):
        result = json.loads(self.vepo("read", revision, path, "--json"))
        assert result["delta_id"] == revision
        return result["content"]

    def graph(self):
        database = (self.directory / ".vepo" / "vepo.db").as_uri() + "?mode=ro"
        with closing(sqlite3.connect(database, uri=True)) as connection:
            parents = defaultdict(set)
            for child, parent in connection.execute("SELECT delta_id, parent_id FROM delta_parents"):
                parents[child].add(parent)
        return dict(parents)

    def export(self, revision):
        self.export_index += 1
        result = json.loads(self.vepo(
            "export", revision, "--branch", f"audit-result-{self.export_index}", "--json",
        ))
        assert result["pushed"] is False
        return result["commit"]

    def tree_leaves(self, commit):
        entries = self.git("ls-tree", "-r", "-z", commit).stdout
        return {
            path: label.split(" ", maxsplit=2)
            for label, path in [entry.split("\t", maxsplit=1) for entry in entries.split("\0") if entry]
        }

    def tracked_status(self):
        return self.git("status", "--porcelain", "--untracked-files=no").stdout


def ancestry_distances(parents, revision):
    distances = {revision: 0}
    remaining = deque([revision])
    while remaining:
        child = remaining.popleft()
        for parent in parents.get(child, ()):
            if parent not in distances:
                distances[parent] = distances[child] + 1
                remaining.append(parent)
    return distances


def common_comparison(parents, *revisions):
    distances = [ancestry_distances(parents, revision) for revision in revisions]
    candidates = set.intersection(*(set(dist) for dist in distances))
    if not candidates:
        return None
    score, revision = min((sum(dist[candidate] for dist in distances), candidate)
                          for candidate in candidates)
    return {"delta_id": revision, "distance_sum": score}


def verify_nonassociativity(fixture):
    # All joins, including the construction joins, must be clean.
    path = "coordinate.txt"
    fixture.new("h")
    h = fixture.replace("h", path, "amber\n")
    m = fixture.new("m")
    fixture.new("k")
    k = fixture.replace("k", path, "indigo\n")

    fixture.fork(m, "m-extended")
    fixture.replace("m-extended", "m-info.txt", "initial\n")
    m_extended = fixture.replace("m-extended", "m-info.txt", "updated\n")
    fixture.fork(k, "k-reverted")
    fixture.replace("k-reverted", path, "base\n")
    k_reverted = fixture.replace("k-reverted", "k-info.txt", "different change\n")

    a = fixture.join("nonassoc-a", h, m)
    b_before_revert = fixture.join("nonassoc-b", h, k_reverted)
    b = fixture.replace("nonassoc-b", path, "base\n")
    c = fixture.join("nonassoc-c", m_extended, k)
    assert [fixture.read(item, path) for item in (a, b_before_revert, b, c)] == [
        "amber\n", "amber\n", "base\n", "indigo\n",
    ]
    assert fixture.conflicts(b) == []

    ab = fixture.join("nonassoc-ab", a, b)
    bc = fixture.join("nonassoc-bc", b, c)
    left = fixture.join("nonassoc-left", ab, c)
    right = fixture.join("nonassoc-right", a, bc)
    values = {label: fixture.read(delta, path)
              for label, delta in {"ab": ab, "bc": bc, "left": left, "right": right}.items()}
    assert values == {"ab": "base\n", "bc": "base\n", "left": "indigo\n", "right": "base\n"}

    parents = fixture.graph()
    comparisons = {
        "a,b": common_comparison(parents, a, b),
        "b,c": common_comparison(parents, b, c),
        "ab,c": common_comparison(parents, ab, c),
        "a,bc": common_comparison(parents, a, bc),
    }
    assert comparisons == {
        "a,b": {"delta_id": h, "distance_sum": 3},
        "b,c": {"delta_id": k, "distance_sum": 5},
        "ab,c": {"delta_id": m, "distance_sum": 5},
        "a,bc": {"delta_id": h, "distance_sum": 4},
    }
    return {
        "h": h, "m": m, "k": k, "a": a, "b_before_revert": b_before_revert, "b": b, "c": c,
        "ab": ab, "bc": bc, "left": left, "right": right,
        "projection": values, "comparison_ancestors": comparisons,
    }


def verify_multiplicity_counterexample(fixture):
    path = "config.ts"
    base = "const settings={east:1,west:2};\n"
    ltext = base.replace("east:1", "east:3")
    rtext = base.replace("west:2", "west:4")
    expected = base.replace("east:1", "east:3").replace("west:2", "west:4")
    fixture.new("multiplicity-left")
    left_ancestor = fixture.replace("multiplicity-left", path, ltext)
    left = fixture.replace("multiplicity-left", "note.txt", "unrelated edit\n")
    fixture.new("multiplicity-right")
    right = fixture.replace("multiplicity-right", path, rtext)
    parents = fixture.graph()
    assert common_comparison(parents, left, right) is None
    assert left_ancestor in ancestry_distances(parents, left)
    assert left_ancestor not in ancestry_distances(parents, right)

    clean = fixture.join("multiplicity-clean", left, right)
    duplicate = fixture.join("multiplicity-duplicate", left, right, left, clean=False)
    ancestor = fixture.join("multiplicity-ancestor", left, right, left_ancestor, clean=False)
    assert fixture.read(clean, path) == expected
    reports = {}
    for label, delta in (("duplicate", duplicate), ("dominated_ancestor", ancestor)):
        assert fixture.read(delta, path) == base
        conflict, = fixture.conflicts(delta)
        assert conflict["path"] == path
        assert conflict["key"] == "decl:settings#body"
        assert {side["delta_id"] for side in conflict["sides"]} == {left, right}
        reports[label] = {"delta_id": delta, "projection": base, "conflict": conflict}
    return {
        "left": left, "right": right, "left_ancestor": left_ancestor,
        "distinct_maximal_inputs": [left, right],
        "binary_merge": {"delta_id": clean, "projection": expected},
        **reports,
    }


def verify_disjoint_path_factorization(fixture):
    root = fixture.new("disjoint-root")
    fixture.fork(root, "disjoint-exec")
    executable = fixture.replace("disjoint-exec", "run.sh", "#!/bin/sh\necho changed\n")
    fixture.fork(root, "disjoint-link")
    fixture.vepo("rm", "disjoint-link", "old-link")
    deletion = fixture.head("disjoint-link")
    fixture.fork(root, "disjoint-nested")
    addition = fixture.replace("disjoint-nested", "nested/added.txt", "added\n")

    ordered_ids = (executable, deletion, addition)
    base = fixture.tree_leaves(fixture.base)
    expected = dict(base)
    for revision, path in zip(ordered_ids, ("run.sh", "old-link", "nested/added.txt"), strict=True):
        tree = fixture.tree_leaves(fixture.export(revision))
        assert {key for key in base.keys() | tree.keys() if base.get(key) != tree.get(key)} == {path}
        if path in tree:
            expected[path] = tree[path]
        else:
            del expected[path]
    assert expected["run.sh"][0] == "100755"
    assert expected["nested/added.txt"][0] == "100644"
    assert expected["keep-link"][0] == "120000"
    assert "old-link" not in expected

    cases = []
    for index, (a, b, c) in enumerate(itertools.permutations(ordered_ids)):
        ab = fixture.join(f"disjoint-ab-{index}", a, b)
        bc = fixture.join(f"disjoint-bc-{index}", b, c)
        results = {
            "flat": fixture.join(f"disjoint-flat-{index}", a, b, c),
            "left": fixture.join(f"disjoint-left-{index}", ab, c),
            "right": fixture.join(f"disjoint-right-{index}", a, bc),
        }
        observed_trees = {}
        for label, revision in results.items():
            commit = fixture.export(revision)
            assert fixture.tree_leaves(commit) == expected, (index, label)
            observed_trees[label] = fixture.git("rev-parse", f"{commit}^{{tree}}").stdout.strip()
        cases.append({"inputs": [a, b, c], "revisions": results, "tree_ids": observed_trees})
    return {"root": root, "expected_leaves": expected, "permutation_cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", default=Path(__file__).resolve().parents[1] / "control", type=Path)
    parser.add_argument("--allow-other-binary", action="store_true",
                        help="Run assertions on another binary without claiming the control revision")
    args = parser.parse_args()
    binary = args.vepo.resolve(strict=True)
    with binary.open("rb") as stream:
        binary_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    if binary_sha256 != CONTROL_SHA256 and not args.allow_other_binary:
        parser.error("Binary differs from pinned control. Specify --allow-other-binary to test it.")
    with TemporaryDirectory(prefix="vepo-algebra-audit-") as directory:
        fixture = Fixture(Path(directory), binary)
        result = {
            "control_source_revision": SOURCE_REVISION if binary_sha256 == CONTROL_SHA256 else None,
            "binary_sha256": binary_sha256,
            "git_base": fixture.base,
            "nonassociativity": verify_nonassociativity(fixture),
            "repair_input_multiplicity": verify_multiplicity_counterexample(fixture),
            "disjoint_path_factorization": verify_disjoint_path_factorization(fixture),
        }
        assert fixture.start_status == fixture.tracked_status() == ""
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
