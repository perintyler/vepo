"""Check the published data without a model, a checkout of earlier commits or network access."""

import collections
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
R = BASE / "controlled"
sys.path[:0] = [str(BASE / "controlled"), str(BASE / "controlled/streams")]
import combine
import policy


def read(f):
    return json.loads(f.read_text())


def rows(f):
    return [json.loads(x) for x in f.read_text().splitlines()]


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def verify_panels():
    entries = rows(R / "episodes.jsonl")
    ids = {r["episode"] for r in entries}
    counts = read(R / "counts.json")
    events = rows(R / "telemetry.jsonl")
    assert len(ids) == len(entries) == counts["sessions"] == 99
    assert all(e["episode"] in ids for e in events)
    assert len(events) == counts["vepo_commands"] == 536
    assert collections.Counter(e["command"] for e in events) == counts["operations"]
    assert sum(e["verified"] for e in entries) == counts["independently_verified"] == 87
    assert sum(e["usd"] is not None for e in entries) == counts["metered"] == 95
    assert math.isclose(sum(e["usd"] or 0 for e in entries), counts["usd_reported"])
    assert {(x["task"], x["submission"]) for x in entries if x["public"]} == {
        (x["task"], x["sha"])
        for x in read(R / "replay/summary.json")["rows"]
        if x["verdict"] == "pass"
    }
    trials = {}
    for name in combine.panels:
        combine.load_trials(trials, R / name, name)
    assert len(trials) == 48
    for e in entries:
        name = e["episode"].split("/")[0]
        if name in combine.panels:
            row = trials[name, e["task"], e["arm"]]
            assert (row["ok"], row["cost"], row["wall"]) == (
                e["verified"],
                e["usd"],
                e["wall_s"],
            )
    for key, expected in read(R / "comparison.json").items():
        result = combine.compute(trials, combine.panels if key == "combined" else [key])
        assert result == expected, key
        print(
            key,
            "verified per dollar vs conventional",
            round(result["relative"]["V/A"]["relative_per_dollar"], 3),
        )


def verify_streams():
    policy.test()
    folder = R / "streams"
    data = rows(folder / "matrix.jsonl")
    attempts = rows(folder / "episodes.jsonl")
    results = read(folder / "summary.json")
    helpers = read(folder / "helpers/summary.json")
    assert len(data) == 16 and len(attempts) == 32 and len(helpers["sessions"]) == 8
    for row in attempts + helpers["sessions"]:
        u = row["usage"]
        assert math.isclose(
            row["usd"],
            (
                2 * u["input_tokens"]
                - 1.9 * u["cached_input_tokens"]
                + 10 * u["output_tokens"]
            )
            / 1e6,
        )
    for arm in ["A", "V"]:
        group = [p for p in attempts if p["arm"] == arm]
        assert len(group) == 16
        assert sum(p["verified"] for p in group) == results["arms"][arm]["verified"]
        assert math.isclose(
            sum(p["usd"] for p in group), results["arms"][arm]["reported_usd"]
        )
    expected = {
        (r["rep"], r["task"], r["mode"]): r
        for r in csv.DictReader((folder / "policy.csv").open())
    }
    assert len(expected) == 160
    for r in data:
        rep, t = r["rep"], r["task"]
        assert r["probe_code"] == digest(BASE / "controlled/streams/probes.py")
        assert r["grader"] == digest(BASE / "controlled/streams/private/held.py")
        bank = r["checks"]
        assert all(r["proposals"][int(i)] == r["scores"][i]["artifact"] for i in bank)
        history = [
            policy.hits(p["checks"]) for p in data if p["rep"] == rep and p["task"] != t
        ]
        assert len(history) == 7
        base = policy.pick(bank, [])
        for a in ("A", "V"):
            (e,) = [
                p for p in attempts if (p["rep"], p["task"], p["arm"]) == (rep, t, a)
            ]
            g = r["scores"]["A" if a == "A" else base]
            assert (
                e["eligible"]
                and e["verified"] == g["passed"]
                and e["sha"] == g["artifact"]
            )
        modes = {"B": {base: 1}, "all": {policy.pick(bank, policy.NAMES): 1}}
        for k in range(8):
            modes[str(k)] = policy.choose(bank, history, k)["votes"]
        for mode, votes in modes.items():
            row = expected[rep, t, mode]
            correct = sum(
                w for i, w in votes.items() if i != "none" and r["scores"][i]["passed"]
            )
            assert math.isclose(float(row["correct"]), correct, abs_tol=1e-9)
            assert math.isclose(
                float(row["abstain"]), votes.get("none", 0), abs_tol=1e-9
            )
            assert math.isclose(
                float(row["switched"]), 1 - votes.get(base, 0), abs_tol=1e-9
            )
    for arm, count in [("short", 0), ("wide", 4)]:
        group = [e for e in helpers["sessions"] if e["arm"] == arm]
        assert len(group) == 4 and sum(e["verified"] for e in group) == count
        assert all(e["verified"] == e["grade"]["passed"] for e in group)
    print("Verified all 160 policy rows and four targeted pairs")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    verify_panels()
    verify_streams()
