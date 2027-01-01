"""Local Jinja study. Run with the queue study requirements and an extracted Jinja 3.1.6 source tree."""

import ast
import itertools
import json
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "archive/scripts"))
from concurrent.futures import ProcessPoolExecutor

from queue_cases import CASES, prepare
from queue_verify import digest, execute, identify, manifest

CASES = {k: v for k, v in CASES.items() if k not in ("flake4", "fixture6")}
LOG = [
    json.loads(x)
    for x in (HERE / "archive/docs/benchmarks/2026-12-15-queue/runs.jsonl")
    .read_text()
    .splitlines()
]


def signals(edits):
    def names(code):
        # Count each identifier once per expression occurrence, including imported names.
        from collections import Counter

        counts = Counter()
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.Name):
                counts[node.id] += 1
            if isinstance(node, ast.alias):
                counts[node.name] += 1
        return counts

    diffs = {}
    for label, (path, code) in edits.items():
        old, new = names(Path(path).read_text()), names(code)
        diffs[label] = (set(old - new), set(new - old))
    for a, b in itertools.combinations(edits, 2):
        lost, gained = diffs[a]
        lost2, gained2 = diffs[b]
        yield (
            a + b,
            bool((lost & lost2) and (gained & gained2)),
            sorted((lost | gained) & (lost2 | gained2)),
        )


def in_fixture(case, source, method):
    prev = os.getcwd()
    with tempfile.TemporaryDirectory() as temp:
        os.chdir(temp)
        try:
            edits = prepare(Path.cwd(), source, case)
            if method == "screen":
                t = []
                for _ in range(7):
                    start = time.monotonic()
                    pairs = list(signals(edits))
                    t.append((time.monotonic() - start) * 1000)
                return {
                    "case": case,
                    "ms": round(statistics.median(t), 2),
                    "pairs": pairs,
                }
            return measure(case, edits, method)
        finally:
            os.chdir(prev)


def fingerprint(path, text):
    return digest((path + "\0" + Path(path).read_text() + "\0" + text).encode())


def prior(held_out, source):
    # Leave one entire batch out. Prior is only from the original queue's first round.
    known = set()
    for row in LOG:
        c = row["case"]
        if (
            c == held_out
            or c not in CASES
            or row["method"] != "queue"
            or row["trial"] != 0
        ):
            continue
        with tempfile.TemporaryDirectory() as p:
            patches = prepare(Path(p), source, c)
            for run in row["runs"]:
                if len(run["set"]) == 1 and not run["pass"]:
                    path, text = patches[run["set"]]
                    known.add(
                        digest(
                            (
                                path + "\0" + (Path(p) / path).read_text() + "\0" + text
                            ).encode()
                        )
                    )
    return known


def measure(case, edits, method):
    labels = CASES[case]
    base = {p: Path(p).read_text() for p, _ in edits.values()}
    spec = {
        "case": case,
        "base": manifest(Path.cwd(), False),
        "edits": {k: (p, digest(t.encode())) for k, (p, t) in edits.items()},
    }
    trace = []

    def check(chosen):
        for x, (p, t) in edits.items():
            Path(p).write_text(t if x in chosen else base[p])
        keys = identify(spec)
        assert keys == "".join(x for x in labels if x in chosen)
        passed, why = execute(spec, False)
        trace.append({"subset": keys, "ok": passed, "witness": why})
        return passed

    groups = list(labels)
    if method != "plain":
        for pair, strong, _ in signals(edits):
            if strong:
                a, b = [next(g for g in groups if x in g) for x in pair]
                if a != b:
                    groups[groups.index(a)] += b
                    groups.remove(b)
    hints = set()
    if method == "history":
        prior_keys = prior(case, SOURCE)
        hints = {x for x, (p, t) in edits.items() if fingerprint(p, t) in prior_keys}
    initial = groups.copy()
    if not check(labels):
        if not check(""):
            raise ValueError("base failed")
        # History can propose an omission, never decide it. Only try a singleton.
        for x in groups:
            if x in hints and check(labels.replace(x, "")):
                groups.remove(x)
                break
        else:
            while groups:
                low, high = 0, len(groups)
                while high - low > 1:
                    mid = (low + high) // 2
                    if check("".join(groups[:mid])):
                        low = mid
                    else:
                        high = mid
                del groups[high - 1]
                if check("".join(groups)):
                    break
    chosen = "".join(x for x in labels if any(x in g for g in groups))
    for p, text in base.items():
        Path(p).write_text(text)
    assert check(chosen)
    return {
        "case": case,
        "groups": initial,
        "hints": sorted(hints),
        "selected": chosen,
        "count": len(trace),
        "trace": trace,
    }


def runner(method):
    with (HERE / (method + ".jsonl")).open("w") as f:
        for case in CASES:
            row = in_fixture(case, SOURCE, method)
            print(json.dumps(row), file=f, flush=True)
            print(method, case, row.get("count"), row.get("selected"), flush=True)


SOURCE = Path(sys.argv[1]).resolve()
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(runner, ["plain", "graph", "history", "screen"]))
