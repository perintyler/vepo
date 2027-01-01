#!/usr/bin/env python3
"""Offline pilot of sibling ranking. Only use trusted fixture repositories."""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from dataclasses import dataclass
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import time

import bench_guard

# Each controlled candidate replaces one complete module. Tests come from outside the candidates.
BASE = {
    "config": "def load(): return {}\ndef version(): return 1",
    "writer": "def save(): return True",
    "version": "def read(): return 1",
    "exporter": "def output(): return 'ok'",
    "formatter": "def render(): return 'ok'",
    "audit": "def log(): return 1",
    "counter": "def load(): return 1",
    "stats": "def count(): return 2",
    "cache": "def entry(): return {}",
    "logger": "def record(): return True",
}
EDITS = {
    "immutable": ("config", "from types import MappingProxyType\ndef load(): return MappingProxyType({})\ndef version(): return 1"),
    "mutate": ("writer", "from config import load\ndef save():\n d=load()\n d['key']=1\n return True"),
    "version": ("version", "from config import version\ndef read(): return version()"),
    "encoded": ("exporter", "def output(): return b'ok'"),
    "format": ("formatter", "from exporter import output\ndef render(): return output() + ''"),
    "audit": ("audit", "from config import load\ndef log(): return len(load())+1"),
    "common_name": ("counter", "def load(): return 1+0"),
    "solo_failure": ("stats", "def count(): return 0"),
    "readonly": ("cache", "def entry(): return ()"),
    "record": ("logger", "from cache import entry\ndef record():\n d=entry()\n d['k']=1\n return True"),
    "alternative": ("config", "def load(): return dict()\ndef version(): return 1"),
    "version_only": ("config", "def load(): return {}\ndef version(): return int('1')"),
}
CHECK = """import config, writer, version, exporter, formatter, audit, counter, stats, cache, logger
assert not config.load()
assert writer.save() and logger.record()
assert version.read() == audit.log() == counter.load() == 1
assert stats.count() == 2 and not cache.entry()
assert exporter.output() in ('ok', b'ok') and formatter.render() == 'ok'
"""
HISTORY = {
    "click": ("656c391b60c93f2cb052967f7e9c66a8d678900d", "click", "test_basic.py"),
    "jinja": ("5ef70112a1ff19c05324ff889dd30405b1002044", "jinja2", "test_api.py"),
}


@dataclass
class Change:
    paths: set
    names: set
    provides: set
    imports: set


def symbols(source):
    return {node.name: ast.dump(node) for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def change(base, edited):
    paths = {p for p in base.keys() | edited.keys() if base.get(p) != edited.get(p)}
    names, provides, imports = set(), set(), set()
    for module in paths:
        a, b = symbols(base.get(module, "")), symbols(edited.get(module, ""))
        for name in a.keys() | b.keys():
            if a.get(name) != b.get(name):
                provides.add((module, name))
                names.add(name)
        tree = ast.parse(edited.get(module, ""))
        reads = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module:
                prefix = module.split(".")[:-node.level] if node.level else []
                for binding in node.names:
                    if (binding.asname or binding.name) in reads:
                        imports.add((".".join(prefix + [node.module]), binding.name))
    return Change(paths, names, provides, imports)


def signals(a, b):
    return dict(files=bool(a.paths & b.paths), names=bool(a.names & b.names),
                imports=bool(a.paths & {m for m, _ in b.imports} or b.paths & {m for m, _ in a.imports}),
                bindings=bool(a.provides & b.imports or b.provides & a.imports))


def classify(views):
    for view in views:
        if len(view) != 2 or view[0] != view[1] or view[0]["status"] == "unknown":
            return "unknown"
    if any(view[0]["status"] != "pass" for view in views[:3]):
        return "preexisting"
    if len({view[0]["tests"] for view in views}) != 1:
        return "unknown"
    return "interaction" if views[3][0]["status"] == "fail" else "clean"


def execute(root, command, package=None):
    env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    try:
        p = subprocess.run([sys.executable, "-B", *command], cwd=root, env=env,
                           capture_output=True, text=True, timeout=45)
    except subprocess.TimeoutExpired:
        return {"status": "unknown", "tests": 0, "reason": "timeout"}
    text = (p.stdout + p.stderr).replace(str(root), "<root>")
    status, tests = "unknown", 1
    if package:
        summary = text.splitlines()[-1] if text else ""
        counts = dict((k, int(n)) for n, k in re.findall(r"(\d+) (passed|failed|errors?|skipped)", summary))
        tests = counts.get("passed", 0) + counts.get("failed", 0)
        if tests and not any(k.startswith("error") for k in counts):
            if p.returncode == 0 and not counts.get("failed"):
                status = "pass"
            elif p.returncode == 1 and counts.get("failed") and "AssertionError" in text:
                status = "fail"
    elif p.returncode == 0:
        status = "pass"
    elif p.returncode == 1 and re.search(r"^(AssertionError|TypeError)", text, re.M):
        status = "fail"
    result = {"status": status, "tests": tests}
    if status != "pass":
        result["reason"] = re.sub(r"\d+\.\d+s", "<time>", text[-450:])
    return result


def controlled_view(modules):
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for name, code in modules.items():
            (root / f"{name}.py").write_text(code + "\n")
        return execute(root, ["-c", CHECK])


def combine(a, b):
    """The only shared module has two independent, single-line base functions."""
    p, x = EDITS[a]
    q, y = EDITS[b]
    if p != q:
        return {p: x, q: y}
    if "version_only" not in (a, b):
        return None
    load_edit, version_edit = (y, x) if a == "version_only" else (x, y)
    return {p: load_edit.rsplit("\n", 1)[0] + "\n" + version_edit.splitlines()[-1]}


def rank(rows):
    """Randomized tie breaking. Keep unknowns and solo failures in the candidate budget."""
    results = {}
    for key in ("random", "files", "names", "imports", "bindings", "prior"):
        totals = Counter()
        for seed in range(100):
            rng = random.Random(seed)
            for task in sorted(EDITS):
                options = [r for r in rows if task in r["pair"] and r["label"] != "conflict"]
                rng.shuffle(options)
                options.sort(key=lambda r: r["signals"].get(key, False), reverse=True)
                positive = [i+1 for i, r in enumerate(options) if r["label"] == "interaction"]
                if positive:
                    totals["eligible"] += 1
                    totals["found"] += int(positive[0] <= 2)
                    totals["checks"] += positive[0]
                    totals["seconds"] += sum(r["seconds"] for r in options[:positive[0]])
                for r in options[:2]:
                    if r["signals"].get(key):
                        totals["warnings"] += 1
                        totals["false"] += int(r["label"] != "interaction")
        results[key] = dict(recall_at_2=totals["found"]/totals["eligible"],
                            mean_rank=totals["checks"]/totals["eligible"],
                            mean_replay_seconds=totals["seconds"]/totals["eligible"],
                            false_warnings_per_task=totals["false"]/(len(EDITS)*100),
                            warnings_per_task=totals["warnings"]/(len(EDITS)*100))
    return results


def controlled():
    changes = {k: change(BASE, {**BASE, p: code}) for k, (p, code) in EDITS.items()}
    predictions = {(a, b): signals(changes[a], changes[b]) for a, b in itertools.combinations(EDITS, 2)}
    rows, failures = [], set()
    for (a, b), scores in predictions.items():
        p, x = EDITS[a]
        q, y = EDITS[b]
        # Only exact previously observed failing pairs can fire this signal.
        # No repeats in a single exhaustive batch is a useful negative control.
        signature = frozenset((EDITS[a], EDITS[b]))
        scores["prior"] = signature in failures
        row = dict(pair=[a, b], signals=scores, label="conflict")
        merged = combine(a, b)
        if merged is not None:
            start = time.monotonic()
            views = [[controlled_view({**BASE, **edits}) for _ in range(2)]
                     for edits in ({}, {p: x}, {q: y}, merged)]
            row.update(label=classify(views), views=views, seconds=time.monotonic()-start)
            if row["label"] == "interaction":
                failures.add(signature)
        rows.append(row)
    return dict(rows=rows, scores=rank(rows), labels=dict(Counter(r["label"] for r in rows)))


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo).decode().strip()


def historical(repo, count):
    """Replay actual merge parents with one focused test file fixed at their common base."""
    pin, package, test = HISTORY[repo.name]
    merges = git(repo, "log", "-200", "--first-parent", "--format=%H %P", pin)
    rows = []
    for entry in merges.splitlines():
        if len(entry.split()) != 3:
            continue
        merge, a, b = entry.split()
        try:
            base = git(repo, "merge-base", a, b)
        except subprocess.CalledProcessError:
            continue
        if base in (a, b) or not all(git(repo, "diff", "--name-only", base, x, "--", "src/") for x in (a, b)):
            continue
        ids = (base, a, b, merge)
        row = dict(ids=ids, label="unknown", test=test)
        start = time.monotonic()
        try:
            auto = subprocess.run(["git", "merge-tree", "--write-tree", a, b], cwd=repo,
                                  text=True, capture_output=True)
            row["merge"] = ("conflict" if auto.returncode == 1 else "unavailable"
                            if auto.returncode else "exact" if auto.stdout.strip() ==
                            git(repo, "rev-parse", f"{merge}^{{tree}}") else "edited")
            modules = []
            for oid in ids[:3]:
                names = git(repo, "ls-tree", "-r", "--name-only", oid, f"src/{package}").splitlines()
                modules.append({p[4:-3].replace("/", "."): git(repo, "show", f"{oid}:{p}")
                                for p in names if p.endswith(".py")})
            row["signals"] = signals(change(modules[0], modules[1]), change(modules[0], modules[2]))
            views = []
            for oid in ids:
                attempts = []
                for _ in range(2):
                    with tempfile.TemporaryDirectory() as d:
                        root = Path(d)
                        for rev, folder in ((oid, "src"), (base, "tests")):
                            archive = subprocess.check_output(["git", "archive", rev, folder], cwd=repo)
                            subprocess.run(["tar", "-xf", "-"], cwd=root, input=archive, check=True)
                        check = (f"import {package}, pathlib, pytest, sys; "
                                 f"assert pathlib.Path({package}.__file__).resolve().is_relative_to(pathlib.Path('src').resolve()); "
                                 "sys.exit(pytest.main(sys.argv[1:]))")
                        attempts.append(execute(root, ["-c", check, "-q", "-p", "no:cacheprovider", f"tests/{test}"], package))
                views.append(attempts)
            row.update(views=views, label=classify(views))
            if row["merge"] != "exact":
                row["observed_label"] = row["label"]
                row["label"] = "unknown"
        except (SyntaxError, UnicodeError, subprocess.CalledProcessError) as exc:
            row["reason"] = str(exc)
        row["seconds"] = time.monotonic() - start
        rows.append(row)
        print(repo.name, merge[:9], row["label"], flush=True)
        if len(rows) == count:
            break
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--history", nargs="*", type=Path, default=[])
    parser.add_argument("--count", type=int, default=6)
    args = parser.parse_args()
    output = dict(start=time.time(), python=sys.version, script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with args.out.open("x") as f:
        if args.history:
            output["history"] = {repo.name: historical(repo, args.count) for repo in args.history}
        else:
            output["controlled"] = controlled()
            print(output["controlled"]["labels"], output["controlled"]["scores"])
        output.update(end=time.time(), guard=bench_guard.record())
        json.dump(output, f, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(bench_guard.main("interaction_bench", main))
