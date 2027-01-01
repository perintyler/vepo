"""Measure queue selection costs. All Git and Vepo refs live in disposable fixtures."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from itertools import combinations
from pathlib import Path

import bench_guard
from queue_cases import CASES, prepare
from queue_verify import digest, manifest

METHODS = ("queue", "rescue", "bisect", "drop")
BUDGET = 21


def run(cwd, *args, codes=(0,), data=None):
    p = subprocess.run(args, cwd=cwd, text=True, input=data, capture_output=True, check=False)
    if p.returncode not in codes:
        raise RuntimeError((args, p.returncode, p.stdout[-600:], p.stderr[-900:]))
    return p.returncode, p.stdout.strip()


def candidates(labels, accepted, budget):
    """Mirror the reviewed probe's largest-first order. Ties cannot improve cardinality."""
    left = budget
    for count in range(1, len(labels) - len(accepted)):
        for omit in combinations(labels, count):
            if left == 0:
                return
            left -= 1
            yield "".join(x for x in labels if x not in omit)


class Batch:
    def __init__(self, root, source, case):
        self.root = root
        self.case = case
        self.labels = CASES[case]
        self.repo = root / "origin"
        self.repo.mkdir()
        self.changes = prepare(self.repo, source, case)
        self.spec = {
            "case": case,
            "labels": self.labels,
            "base": manifest(self.repo),
            "edits": {k: (p, digest(v.encode())) for k, (p, v) in self.changes.items()},
        }
        self.git(self.repo, "init", "-q", "-b", "base")
        self.git(self.repo, "add", "-f", ".")
        self.git(self.repo, "commit", "-qm", "base")
        self.base = self.git(self.repo, "rev-parse", "HEAD")
        self.vepo("init")
        self.vepo("new", "baseline")
        self.refs = {}
        for key, (path, text) in self.changes.items():
            self.vepo("fork", "baseline", "edit-" + key)
            self.vepo("edit", "edit-" + key, path, "--stdin", data=text)
            # Equal inputs for Git: one independent commit per patch on the same base.
            (self.repo / path).write_text(text)
            self.git(self.repo, "add", path)
            tree = self.git(self.repo, "write-tree")
            self.refs[key] = self.git(self.repo, "commit-tree", tree, "-p", self.base, "-m", key)
            self.git(self.repo, "update-ref", "refs/heads/patch-" + key, self.refs[key])
            self.git(self.repo, "restore", "--source=HEAD", "--staged", "--worktree", path)
        self.pins = self.snapshot()
        self.ids = {k: self.pins[0]["edit-" + k] for k in self.labels}
        if len(set(self.ids.values())) != len(self.labels):
            raise ValueError("duplicate inputs")

    def git(self, repo, *args):
        return run(repo, "git", *args)[1]

    def vepo(self, *args, **kw):
        return run(self.repo, "vepo", *args, **kw)

    def snapshot(self):
        status = json.loads(self.vepo("status", "--json")[1])
        if status["head"] != self.base or any(d["base_oid"] != self.base for d in status["deltas"]):
            raise ValueError("base moved")
        return ({d["name"]: d["id"] for d in status["deltas"]}, self.git(self.repo, "show-ref"))

    def verify(self, labels):
        ids = [self.ids[x] for x in labels]
        rc, raw = self.vepo("verify", *ids, "--json", "--", *self.command, codes=(0, 17))
        v = json.loads(raw)
        if (
            v["pinned_delta_ids"] != ids
            or v["pinned_base_oid"] != self.base
            or v["runner_mutated_inputs"]
            or v["command"] != self.command
            or v["exit_code"] != rc
            or v["inconclusive_reason"]
            or v["verdict"] != ("failed" if rc else "passed")
        ):
            raise ValueError(v)
        return rc == 0

    def queue(self, rescue):
        rc, raw = self.vepo(
            "queue", "--json", "--strict", *self.ids.values(), "--", *self.command, codes=(0, 1, 3)
        )
        report = json.loads(raw)
        if report["landed_oid"] is not None or any(
            v["exit_code"] != 17 for v in report["solo_failures"].values()
        ):
            raise ValueError(report)
        lookup = {v: k for k, v in self.ids.items()}
        self.authoritative = "".join(lookup[s] for s in report["accepted"])
        self.strict_exit = rc
        if not rc and self.authoritative != self.labels:
            raise ValueError(report)
        if rescue and rc:
            # The queue has no batch exit in its report. Charge this replay to rescue.
            if self.verify(self.labels):
                raise RuntimeError("failed batch did not reproduce")
            for subset in candidates(self.labels, self.authoritative, BUDGET):
                if self.verify(subset):
                    if not self.verify(subset):
                        raise RuntimeError("proposal did not reproduce")
                    return subset
        return self.authoritative

    def linear(self, labels):
        head = self.base
        history = {}
        for key in labels:
            tree = self.git(self.work, "merge-tree", "--write-tree", head, self.refs[key])
            head = self.git(self.work, "commit-tree", tree, "-p", head, "-m", key)
            history[head] = key
        return head, history

    def checkout_test(self, head):
        self.git(self.work, "checkout", "-q", "--detach", head)
        return run(self.work, *self.command, codes=(0, 17))[0] == 0

    def git_search(self, drop):
        labels = self.labels
        head, history = self.linear(labels)
        self.git(self.work, "branch", "batch", head)
        if self.checkout_test("batch"):
            return labels
        if drop:
            for k in labels:
                alt = labels.replace(k, "")
                if self.checkout_test(self.linear(alt)[0]):
                    return alt
        # Establish a passing lower endpoint instead of assuming one. Reuse it for
        # subsequent bisections. Rebuild and retest the remainder after each drop.
        if not self.checkout_test(self.base):
            raise RuntimeError("bad baseline")
        while labels:
            if len(labels) == 1:
                return ""
            self.git(self.work, "bisect", "start", head, self.base)
            try:
                self.git(self.work, "bisect", "run", *self.command)
                bad = self.git(self.work, "rev-parse", "refs/bisect/bad")
            finally:
                self.git(self.work, "bisect", "reset")
            labels = labels.replace(history[bad], "")
            head, history = self.linear(labels)
            if self.checkout_test(head):
                return labels
        return ""

    def measure(self, method, trial):
        self.authoritative = None
        self.strict_exit = None
        self.work = self.root / f"git-{trial}-{method}"
        if method in ("bisect", "drop"):
            self.git(self.root, "clone", "-q", "--no-hardlinks", str(self.repo), str(self.work))
        spec = self.root / f"{method}-{trial}.json"
        spec.write_text(json.dumps(dict(self.spec, round=trial)))
        self.command = [
            sys.executable,
            "-B",
            str(Path(__file__).with_name("queue_verify.py").resolve()),
            str(spec),
        ]
        log = spec.with_suffix(".jsonl")

        def ledger():
            if spec.with_suffix(".error").exists():
                raise RuntimeError(spec.with_suffix(".error").read_text())
            return [json.loads(x) for x in log.read_text().splitlines()]

        start = time.monotonic()
        try:
            if method in ("queue", "rescue"):
                chosen = self.queue(method == "rescue")
            else:
                chosen = self.git_search(method == "drop")
            select_s = time.monotonic() - start
            checks = ledger()
            if not any(r["set"] == self.labels for r in checks):
                raise RuntimeError("missing full batch verification")
            if chosen and not any(r["set"] == chosen and r["pass"] for r in checks):
                raise RuntimeError("unverified selection")
            # Independently reconstruct the proposed tree and run the complete suite.
            audit = self.root / f"audit-{method}-{trial}"
            # Preserve link targets and modes; a dereferenced link could hide drift.
            shutil.copytree(
                self.repo,
                audit,
                symlinks=True,
                ignore=lambda directory, names: (
                    {".git", ".vepo"} if Path(directory) == self.repo else set()
                ),
            )
            if manifest(audit) != self.spec["base"]:
                raise RuntimeError("audit base changed")
            for key in chosen:
                path, text = self.changes[key]
                (audit / path).write_text(text)
            ok = run(audit, *self.command, codes=(0, 17))[0] == 0
            wall = time.monotonic() - start
            all_runs = ledger()
            audited = all_runs[len(checks) :]
            if len(audited) != (3 if self.case == "flake4" else 1) or any(
                r["set"] != chosen for r in audited
            ):
                raise RuntimeError("incomplete audit")
        finally:
            if spec.with_suffix(".error").exists():
                raise RuntimeError(spec.with_suffix(".error").read_text())
        if (
            self.snapshot() != self.pins
            or manifest(self.repo) != self.spec["base"]
        ):
            raise RuntimeError("original refs or sources changed")
        return {
            "case": self.case,
            "method": method,
            "trial": trial,
            "labels": self.labels,
            "selected": chosen,
            "accepted": self.authoritative,
            "strict_exit": self.strict_exit,
            "ok": ok,
            "checks": len(checks),
            "total": len(all_runs),
            "select_s": round(select_s, 5),
            "wall_s": round(wall, 5),
            "runs": all_runs,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Unpacked Jinja2 3.1.6 sdist")
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--cases", nargs="+", choices=CASES, default=list(CASES))
    parser.add_argument("--rounds", type=int, default=3)
    opts = parser.parse_args()
    opts.out.mkdir()
    vepo = shutil.which("vepo")
    if not vepo:
        parser.error("vepo not found")
    for name in list(os.environ):
        if name.startswith(("VEPO_", "GIT_", "PYTEST_")) and not name.startswith("VEPO_BENCH_"):
            del os.environ[name]
    os.environ.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Fixture",
        GIT_COMMITTER_NAME="Fixture",
        GIT_AUTHOR_EMAIL="test@example.invalid",
        GIT_COMMITTER_EMAIL="test@example.invalid",
        VEPO_EVENTS="off",
        LC_ALL="C.UTF-8",
    )
    basehome = Path.home()
    records = []
    for index, case in enumerate(opts.cases):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            os.environ["HOME"] = str(root)
            os.environ["TMPDIR"] = str(root)
            os.environ["VEPO_SKELETON_DIR"] = str(root / "pool")
            os.environ["VEPO_INDEX_DIR"] = str(root / "index")
            batch = Batch(root, opts.source.resolve(), case)
            try:
                for trial in range(opts.rounds):
                    offset = (trial + index) % len(METHODS)
                    rows = {}
                    for method in METHODS[offset:] + METHODS[:offset]:
                        row = batch.measure(method, trial)
                        rows[method] = row
                        records.append(row)
                        print(
                            case,
                            trial,
                            method,
                            row["selected"] or "-",
                            row["total"],
                            round(row["wall_s"], 2),
                            row["ok"],
                            flush=True,
                        )
                        with (opts.out / "runs.jsonl").open("a") as fp:
                            fp.write(json.dumps(row) + "\n")
                    if (
                        rows["queue"]["accepted"] != rows["rescue"]["accepted"]
                        or rows["queue"]["strict_exit"] != rows["rescue"]["strict_exit"]
                    ):
                        raise RuntimeError("queue decision changed")
            finally:
                os.environ["HOME"] = str(basehome)
                os.environ.pop("TMPDIR", None)
    (opts.out / "load.json").write_text(json.dumps(bench_guard.record(), indent=2) + "\n")
    return int(any(not row["ok"] for row in records))


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("queue_bench", main, own_load=min(8, os.cpu_count() or 1)))
