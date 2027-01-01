"""Replay the readable, coupled and unavailable cases on one Vepo binary."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import tempfile


CHOICES = list(product(range(2), repeat=2))
CASE = "case.ts"
PROBE = "probe.ts"
GUARD = "guard.ts"


def require(test, evidence):
    if not test:
        raise AssertionError(evidence)


def rank(rows):
    matrix = [[Fraction(x) for x in row] for row in rows]
    pivots = 0
    for col in range(len(matrix[0])):
        pivot = next((i for i in range(pivots, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        matrix[pivot], matrix[pivots] = matrix[pivots], matrix[pivot]
        for i in range(pivots + 1, len(matrix)):
            factor = matrix[i][col] / matrix[pivots][col]
            matrix[i] = [x - factor * y for x, y in zip(matrix[i], matrix[pivots])]
        pivots += 1
    return pivots


class Replay:
    def __init__(self, binary, repo, scratch):
        self.binary, self.repo = binary, repo
        self.env = {
            "PATH": os.environ["PATH"],
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
            "GIT_AUTHOR_DATE": "2026-01-01T00:00:00Z",
            "GIT_COMMITTER_DATE": "2026-01-01T00:00:00Z",
            "VEPO_DATA_DIR": str(scratch / "events"),
        }
        self.calls = Counter()
        self.pins = {}

    def run(self, args, data=None, expected=0):
        self.calls[args[0].name if isinstance(args[0], Path) else args[0]] += 1
        call = subprocess.run(args, cwd=self.repo, env=self.env, input=data,
                              text=True, capture_output=True, timeout=10)
        require(call.returncode == expected, (args[1:], call.returncode, call.stderr, call.stdout))
        return call.stdout

    def cli(self, *args, data=None, expected=0):
        return self.run([self.binary, *args], data=data, expected=expected)

    def leaf(self, target, path):
        row = json.loads(self.cli("read", target, path, "--json"))
        require(row["path"] == path and row["executable"] is False, row)
        return row

    def setup(self):
        self.run(["git", "init", "-q", "--template="])
        (self.repo / CASE).write_text("0\n")
        (self.repo / GUARD).write_text("const independentGuard = 2718;\n")
        self.run(["git", "add", CASE, GUARD])
        self.run(["git", "-c", "commit.gpgsign=false", "commit", "-qm", "observer control"])
        self.cli("init")
        for name in ("A", "B"):
            self.cli("new", name, "--author", name)
            seed = json.loads(self.cli("op", "log", "--ref", name, "-l", "1", "--json"))[0]
            self.cli("edit", name, CASE, "--expected-delta-id", seed["new_delta_id"], "--stdin", data="1\n")
            self.pins[name] = self.leaf(name, CASE)["delta_id"]
        require(self.pins["A"] != self.pins["B"], self.pins)
        self.cli("fork", self.pins["A"], "C")
        self.cli("edit", "C", CASE, "--expected-delta-id", self.pins["A"], "--stdin", data="0\n")
        self.pins["C"] = self.leaf("C", CASE)["delta_id"]
        for name in ("A", "B"):
            self.cli("compose", self.pins[name], self.pins["C"], "--as", name + "C", "--fail-on-conflict")
            self.pins[name + "C"] = self.leaf(name + "C", CASE)["delta_id"]
        return self.run(["git", "rev-parse", f"HEAD:{GUARD}"]).strip()

    def cases(self):
        result = {}
        for x, u in CHOICES:
            for y, v in CHOICES:
                name = f"cell{x}{u}{y}{v}"
                base = self.pins["AB"[x] + ("C" if y else "")]
                self.cli("fork", base, name)
                source = f"const bits = '{'0' * (u + v)}';\n"
                self.cli("edit", name, PROBE, "--expected-delta-id", base, "--stdin", data=source)
                row = self.leaf(name, PROBE)
                require(row["content"] == source, row)
                result[x, u, y, v] = row["delta_id"]
        return result

    def observe(self, target, expect, *, missing=False):
        output = self.cli("syntax", "--delta", target, "--json", CASE, PROBE, GUARD, expected=2 if missing else 0)
        row, = json.loads(output)["results"]
        require(row["delta_id"] == target, row)
        if missing:
            require(row["status"] == "unavailable" and "missing Git object" in row["error"]
                    and "files" not in row, row)
            return {"value": "unavailable", "diagnostic": row["error"]}
        require(row["status"] == "clean" and [leaf["path"] for leaf in row["files"]] == [CASE, PROBE, GUARD]
                and all(leaf["issue"] is None and leaf["executable"] is False for leaf in row["files"]), row)
        case = self.leaf(target, CASE)
        require(case["delta_id"] == target and case["content"] in {"0\n", "1\n"}, case)
        h = int(case["content"].strip())
        u, v = expect
        hit = self.cli("grep", "--max", "1", target, "00", PROBE, expected=0 if u == v == 1 else 1)
        l = int(not hit.strip())
        require(l == int(u + v < 2), (u, v, hit))
        return {"value": h * l, "history": h, "literal": l, "mode": case["executable"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--arm", required=True)
    parser.add_argument("--expected-binary-sha", required=True)
    parser.add_argument("--source-revision", required=True)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    with binary.open("rb") as handle:
        binary_sha = hashlib.file_digest(handle, "sha256").hexdigest()
    require(binary_sha == args.expected_binary_sha, ("binary digest mismatch", args.arm, binary_sha))
    binary_version = subprocess.check_output([binary, "--version"], text=True, timeout=10).strip()
    with tempfile.TemporaryDirectory(prefix="r2-observe-") as folder:
        scratch = Path(folder)
        repo = scratch / "repo"
        repo.mkdir()
        fixture = Replay(binary, repo, scratch)
        guard = fixture.setup()
        pins = fixture.cases()
        independent = [[fixture.observe(pins[x, u, y, v], (u, v)) for y, v in CHOICES] for x, u in CHOICES]
        coupled = [[fixture.observe(pins[x, u, y, y], (u, y)) for y in range(2)] for x, u in CHOICES]
        require(coupled == [[row[0], row[3]] for row in independent], coupled)
        matrix = [[entry["value"] for entry in row] for row in independent]
        diagonal = [[entry["value"] for entry in row] for row in coupled]
        require(matrix == [[1, 1, 0, 0], [1, 0, 0, 0], [1, 1, 1, 1], [1, 0, 1, 0]], matrix)
        require([any(row) for row in matrix] == [any(row) for row in diagonal] == [True] * 4, diagonal)
        transposed_axes = [[matrix[2 * x + u][2 * y + v] for u, v in CHOICES] for x, y in CHOICES]
        noop_split = [[matrix[2 * x + u][v] for _, v in CHOICES] for x, u in CHOICES]
        ranks = {"cartesian": rank(matrix), "coupled": rank(diagonal),
                 "grouped_by_observer": rank(transposed_axes), "noop_merge": rank(noop_split)}
        require(ranks == {"cartesian": 4, "coupled": 2, "grouped_by_observer": 1, "noop_merge": 2}, ranks)

        tape = [(pins[1, 1, 1, 0], (1, 0)), (pins[1, 1, 1, 1], (1, 1)),
                (pins[1, 1, 1, 0], (1, 0))]
        readable = [fixture.observe(target, params) for target, params in tape]
        require([row["value"] for row in readable] == [1, 0, 1], readable)
        loose = repo / ".git" / "objects" / guard[:2] / guard[2:]
        detached = scratch / "guard-blob"
        loose.rename(detached)
        try:
            unavailable = [fixture.observe(target, params, missing=True) for target, params in tape]
        finally:
            detached.rename(loose)
        restored = [fixture.observe(target, params) for target, params in tape]
        require(restored == readable, restored)
        raw = {"arm": args.arm, "binary_sha256": binary_sha, "binary_version": binary_version,
               "source_revision": args.source_revision,
               "pins": fixture.pins, "cells": {str(k): v for k, v in pins.items()},
               "unavailable": unavailable, "commands": dict(fixture.calls)}
        args.raw.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
        summary = {"cartesian": independent, "coupled": coupled, "ranks": ranks,
                   "required_source_loss": {"before": readable, "missing": [row["value"] for row in unavailable],
                                            "restored": restored},
                   "row_existential": [any(row) for row in matrix]}
        print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
