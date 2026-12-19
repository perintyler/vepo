"""Check the published study tables offline, without executing model output."""

import csv
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "controlled"


def rows(name):
    return [json.loads(line) for line in (DATA / name).read_text().splitlines()]


def read(name):
    return json.loads((DATA / name).read_text())


def check_archive():
    if not __debug__:
        raise RuntimeError("Verification requires Python assertions")
    for file in ROOT.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
            if "://" not in link:
                assert (file.parent / link).is_file(), (file, link)
    for file in ROOT.rglob("*.py"):
        compile(file.read_bytes(), str(file), "exec")
    for file in ROOT.rglob("*.json"):
        json.loads(file.read_text())
    for file in ROOT.rglob("*.jsonl"):
        for line in file.read_text().splitlines():
            json.loads(line)

    ledger = rows("episodes.jsonl")
    counts = read("counts.json")
    assert len({x["episode"] for x in ledger}) == len(ledger) == counts["sessions"] == 99
    assert sum(x["verified"] for x in ledger) == counts["independently_verified"]
    assert sum(x["usd"] is not None for x in ledger) == counts["metered"]
    assert math.isclose(sum(x["usd"] or 0 for x in ledger), counts["usd_reported"])
    assert len(rows("telemetry.jsonl")) == counts["vepo_commands"]
    assert read("replay/summary.json")["passed"] == counts["distinct_artifacts"]

    panels = {}
    for panel in ("transfer", "replication"):
        with (DATA / panel / "trials.csv").open(newline="") as table:
            panels[panel] = list(csv.DictReader(table))
        assert len({(x["task"], x["arm"]) for x in panels[panel]}) == len(panels[panel]) == 24
    panels["combined"] = panels["transfer"] + panels["replication"]
    for panel, attempts in panels.items():
        expected = read("comparison.json")[panel]["arms"]
        for arm in "AGVM":
            group = [x for x in attempts if x["arm"] == arm]
            assert len(group) == expected[arm]["n"]
            assert sum(x["verified"] == "True" for x in group) == expected[arm]["verified"]
            assert sum(not x["usd"] for x in group) == expected[arm]["missing"]
            assert math.isclose(sum(float(x["usd"] or 0) for x in group), expected[arm]["reported_usd"])
        ratio = expected["V"]["per_dollar"] / expected["A"]["per_dollar"]
        print(f"{panel}: {ratio:.3f} times the verified solutions per model dollar")

    streams = rows("streams/episodes.jsonl")
    summary = read("streams/summary.json")
    assert len({(x["rep"], x["task"], x["arm"]) for x in streams}) == len(streams) == 32
    assert len(rows("streams/telemetry.jsonl")) == sum(summary["commands"].values())
    for arm in "AV":
        group = [x for x in streams if x["arm"] == arm]
        assert len(group) == 16
        assert sum(x["verified"] for x in group) == summary["arms"][arm]["verified"]
        assert math.isclose(sum(x["usd"] for x in group), summary["arms"][arm]["reported_usd"])
    with (DATA / "streams/policy.csv").open(newline="") as table:
        cases = list(csv.DictReader(table))
    for mode, totals in summary["selectors"].items():
        selected = [x for x in cases if x["mode"] == mode]
        assert len(selected) == 16
        for key in ("correct", "wrong", "abstain", "switched"):
            assert math.isclose(sum(float(x[key]) for x in selected), totals[key])
    diagnostic = read("streams/helpers/summary.json")
    assert len(rows("streams/helpers/telemetry.jsonl")) == diagnostic["commands"]
    for arm, correct in (("short", 0), ("wide", 4)):
        group = [x for x in diagnostic["sessions"] if x["arm"] == arm]
        assert len(group) == 4 and sum(x["verified"] for x in group) == correct
    print("Verified normalized tables for 99 study, 32 iterator and 8 diagnostic sessions.")


if __name__ == "__main__":
    check_archive()
