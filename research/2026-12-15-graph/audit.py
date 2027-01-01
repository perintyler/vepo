"""Audit the saved ledgers without running any external command or verifier."""

import json
from pathlib import Path

HOME = Path(__file__).resolve().parent
CASES = {
    "clean4": "abcd",
    "single4": "abXc",
    "single16": "abcdefghijkXlmno",
    "two8": "aXbcdYef",
    "pair8": "abLcdeRf",
    "dependency4": "PXCa",
    "indirect8": "abcMdefg",
}
EXPECTED = {
    "plain": (51, 43),
    "graph": (47, 45),
    "history": (40, 45),
    "linux/plain": (51, 43),
    "linux/graph": (47, 45),
    "linux/online": (42, 45),
    "linux/control": (52, 45),
}


def read(name):
    rows = [
        json.loads(line) for line in (HOME / (name + ".jsonl")).read_text().splitlines()
    ]
    assert [r["case"] for r in rows] == list(CASES)
    return rows


def validate(name):
    rows = read(name)
    for r in rows:
        case = r["case"]
        batch = CASES[case]
        entries = r["trace"]
        assert entries[0]["subset"] == batch
        assert r["count"] == len(entries)
        # The audit must repeat a passing selection, in original patch order.
        assert entries[-1] == entries[-2]
        assert entries[-1] == {"subset": r["selected"], "ok": True, "witness": "suite"}
        for x in entries:
            subset = x["subset"]
            assert "".join(k for k in batch if k in subset) == subset
            assert not (x["ok"] and x["witness"] != "suite")
            # Check the observed outcomes against the seeded interactions.
            should_pass = not any(c in subset for c in "XYM")
            should_pass &= not ("L" in subset and "R" in subset)
            should_pass &= ("P" in subset) == ("C" in subset)
            assert x["ok"] is should_pass, (case, subset)
    calls = sum(r["count"] for r in rows)
    selected = sum(len(r["selected"]) for r in rows)
    assert (calls, selected) == EXPECTED[name]
    print(name, calls, "checks,", selected, "changes retained")
    return calls


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to audit this study")
    assert sum(validate(name) for name in EXPECTED) == 330
    for policy in ["plain", "graph"]:

        def summary(rows):
            return [[(x["subset"], x["ok"]) for x in r["trace"]] for r in rows]

        assert summary(read(policy)) == summary(read("linux/" + policy))
    pairs = [p for r in read("screen") for p in r["pairs"]]
    assert len(pairs) == 222 and sum(bool(p[2]) for p in pairs) == 111
    assert [p[0] for p in pairs if p[1]] == ["PC"]
    assert [r["hints"] for r in read("linux/online")] == [
        [],
        [],
        ["X"],
        ["X"],
        [],
        ["X"],
        [],
    ]
    print("Verified all 49 decisions, 330 calls and 222 pair summaries")
