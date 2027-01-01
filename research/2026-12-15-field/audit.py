"""Validate each raw ledger before calculating medians and ranges."""

import json
from pathlib import Path
from statistics import median

from history import cases

base = Path(__file__).parent / "ledgers"


def read(name):
    return [
        json.loads(line) for line in (base / (name + ".jsonl")).read_text().splitlines()
    ]


def metric(values):
    return f"{median(values):.2f} ({min(values):.2f}–{max(values):.2f})"


def main():
    methods = ["git", "git-src", "graph", "git-imports"]
    total = dict.fromkeys(methods, 0)
    n = 0
    for name, (_, bad, fix, *_) in cases.items():
        truth = read(name + "-audit")
        assert len(truth) == 18
        repaired = truth.pop()
        assert repaired["sha"].startswith(fix) and not repaired["bad"]
        flags = [row["bad"] for row in truth]
        assert flags == sorted(flags) and not flags[0] and flags[-1]
        i = flags.index(True)
        assert truth[i]["sha"].startswith(bad)
        table = {row["sha"]: row for row in truth}
        rows = read(name + "-results")
        assert len(rows) == 12
        tree_ids = set()
        for method in methods:
            runs = [row for row in rows if row["method"] == method]
            assert [row["trial"] for row in runs] == [0, 1, 2]
            for r in runs:
                log = f"{name}-{r['trial']}-{method}"
                data = read(log)
                assert r["first_bad"] == truth[i]["sha"] and r["correct"]
                assert len(data) == r["checks"]
                assert all(
                    table[x["sha"]]["bad"] == x["bad"]
                    and table[x["sha"]]["witness"] == x["witness"]
                    for x in data
                )
                assert [x["sha"] for x in data[:2] + data[-2:]] == [
                    truth[j]["sha"] for j in [0, -1, i - 1, i]
                ]
                omitted = read(log + "-omit")
                assert len(omitted) == 2 and not any(x["bad"] for x in omitted)
                tree_ids.update(x["sha"] for x in omitted)
                n += len(data) + len(omitted)
            counts = {r["checks"] for r in runs}
            assert len(counts) == 1
            calls = counts.pop()
            total[method] += calls
            print(
                f"| {name} | {method} | {calls} | {metric([r['seconds'] for r in runs])} | {calls + 2} |"
            )
        assert len(tree_ids) == 1
    print(total, n, "charged executions plus 54 audit executions")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    main()
