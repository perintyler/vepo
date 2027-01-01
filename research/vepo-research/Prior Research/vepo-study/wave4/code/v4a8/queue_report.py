"""Validate a complete queue trial ledger and render reproducible Markdown tables."""

import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median
import math

from queue_bench import CASES, METHODS

NAMES = {
    "queue": "Current queue",
    "rescue": "Queue + rescue",
    "bisect": "Git bisect",
    "drop": "Git drop",
}
TITLES = {
    "clean4": "All pass · 4",
    "single4": "One bad change · 4",
    "single16": "One bad change · 16",
    "two8": "Two independent failures · 8",
    "pair8": "Incompatible pair · 8",
    "dependency4": "Split rename and independent failure · 4",
    "indirect8": "Misleading failure · 8",
    "flake4": "Flaky test · 4",
    "fixture6": "Six-change reference fixture",
}


def validate(row):
    def finite_number(value):
        return type(value) in (int, float) and (type(value) is int or math.isfinite(value))

    def integer(value):
        return type(value) is int

    for key in ("select_s", "wall_s"):
        if key not in row or not finite_number(row[key]):
            raise ValueError("invalid charges or timing")
    for key in ("checks", "total"):
        if key not in row or not integer(row[key]):
            raise ValueError("invalid charges or timing")
    if "trial" in row and (not integer(row["trial"]) or row["trial"] < 0):
        raise ValueError("invalid trial")
    if "ok" not in row or type(row["ok"]) is not bool:
        raise ValueError("invalid verdict")
    if "injected" in row and type(row["injected"]) is not bool:
        raise ValueError("invalid injection")
    labels = CASES[row["case"]]
    chosen = row["selected"]
    runs = row["runs"]
    quorum = 3 if row["case"] == "flake4" else 1
    if (
        row["labels"] != labels
        or row["total"] != len(runs)
        or not runs
        or row["checks"] != len(runs) - quorum
        or row["checks"] < quorum
        or row["checks"] % quorum
        or row["select_s"] <= 0
        or row["wall_s"] <= row["select_s"]
    ):
        raise ValueError("invalid charges or timing")
    if any(
        r["set"] != "".join(k for k in labels if k in r["set"])
        or type(r["pass"]) is not bool
        or not finite_number(r.get("seconds"))
        or r["seconds"] < 0
        for r in runs
    ):
        raise ValueError("invalid observation")
    if any(r["set"] != labels for r in runs[:quorum]) or any(
        r["set"] != chosen for r in runs[-quorum:]
    ):
        raise ValueError("wrong batch or audit tree")
    if quorum == 3 and (
        chosen != labels
        or any(
            r["set"] != labels
            or r["injected"] != ((i + row["trial"]) % 5 == 0)
            or r["injected"] == r["pass"]
            for i, r in enumerate(runs)
        )
    ):
        raise ValueError("incorrect flaky schedule or decision")
    if chosen and not any(r["set"] == chosen and r["pass"] for r in runs[:-quorum]):
        raise ValueError("no successful pre-audit observation")
    if (sum(r["pass"] for r in runs[-quorum:]) > quorum // 2) != row["ok"]:
        raise ValueError("incorrect final verdict")
    if row["method"] == "queue" and chosen != row["accepted"]:
        raise ValueError("queue result changed")


def load(run_dir):
    load_record = json.loads((run_dir / "load.json").read_text())
    if load_record.get("noisy") is not False:
        raise ValueError("missing clean load record")
    data = defaultdict(dict)
    for line in (run_dir / "runs.jsonl").read_text().splitlines():
        r = json.loads(line)
        if "trial" not in r or type(r["trial"]) is not int or r["trial"] < 0:
            raise ValueError("invalid trial")
        validate(r)
        key = r["case"], r["method"]
        if r["trial"] in data[key]:
            raise ValueError("duplicate observation")
        data[key][r["trial"]] = r
    trials = sorted(data["clean4", "queue"])
    if len(trials) < 3 or trials != list(range(len(trials))):
        raise ValueError("need at least three complete rounds")
    if set(data) != {(case, m) for case in CASES for m in METHODS}:
        raise ValueError("incomplete matrix")
    if any(sorted(x) != trials for x in data.values()):
        raise ValueError("unbalanced trials")
    for case in CASES:
        for trial in trials:
            q = data[case, "queue"][trial]
            alt = data[case, "rescue"][trial]
            if any(q[k] != alt[k] for k in ("accepted", "strict_exit")):
                raise ValueError("queue proposal changed the original answer")
            if alt["checks"] < q["checks"]:
                raise ValueError("missing queue executions")
    return data, trials


def interval(values, precision=0):
    def fmt(x):
        return f"{x:.{precision}f}"

    middle = median(values)
    if not precision and int(middle) != middle:
        middle = str(middle)
    else:
        middle = fmt(middle)
    return f"{middle} ({fmt(min(values))}–{fmt(max(values))})"


def rows(data, case, method, trials):
    return [data[case, method][i] for i in trials]


def render(data, trials):
    out = [
        "# Queue benchmark tables",
        "",
        f"{len(trials)} rounds. Each number is the median (minimum–maximum). Tests and times include the independent audit in the total columns. Selected letters are proposed changes. No changes landed. Lost letters identify a verified strict superset another method found in the same trial.",
        "",
    ]
    real = [c for c in CASES if c not in ("fixture6", "flake4")]
    out.extend(
        [
            "## Seven deterministic Jinja batches per round",
            "",
            "| Strategy | Total tests | Total seconds | Selected changes | Failed audits |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for method in METHODS:
        block = [[data[c, method][trial] for c in real] for trial in trials]
        totals = [sum(r["total"] for r in group) for group in block]
        wall = [sum(r["wall_s"] for r in group) for group in block]
        count = [sum(len(r["selected"]) for r in group) for group in block]
        bad = sum(not r["ok"] for group in block for r in group)
        out.append(
            f"| {NAMES[method]} | {interval(totals)} | {interval(wall, 2)} | {interval(count)} | {bad} |"
        )
    for case, labels in CASES.items():
        out.extend(
            [
                "",
                f"## {TITLES[case]}",
                "",
                f"Input order `{labels}`",
                "",
                "| Strategy | Tests to select | Total tests | Selection s | Total s | Selected | Passed audits | Lost |",
                "|---|---:|---:|---:|---:|---|---:|---|",
            ]
        )
        for method in METHODS:
            group = rows(data, case, method, trials)
            values = [
                interval([r[key] for r in group], digits)
                for key, digits in [("checks", 0), ("total", 0), ("select_s", 2), ("wall_s", 2)]
            ]
            choices = ", ".join(sorted({r["selected"] or "∅" for r in group}))
            lost = set()
            for r in group:
                for m in METHODS:
                    other = data[case, m][r["trial"]]
                    if other["ok"] and set(r["selected"]) < set(other["selected"]):
                        lost.update(set(other["selected"]) - set(r["selected"]))
            out.append(
                "| "
                + " | ".join(
                    [
                        NAMES[method],
                        *values,
                        choices,
                        f"{sum(r['ok'] for r in group)}/{len(trials)}",
                        "".join(k for k in labels if k in lost) or "—",
                    ]
                )
                + " |"
            )
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    data, trials = load(Path(sys.argv[1]))
    print(render(data, trials), end="")
    raise SystemExit(int(any(not r["ok"] for group in data.values() for r in group.values())))
