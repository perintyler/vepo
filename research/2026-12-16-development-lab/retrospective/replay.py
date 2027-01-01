"""Offline retrospective on the two rust-lang/rust #94927 approvals."""
import json
from pathlib import Path

record = json.loads(Path(__file__).with_name("record.json").read_text())
events = sorted(record["events"], key=lambda event: event["time"])
first, last = [e for e in events if "approved" in e]


def match(a, b):
    if not a or not b:
        return "unknown"
    return "yes" if a == b else "different"


def audit(rows, cutoff):
    before = [e for e in rows if e["time"] <= cutoff]
    after = [e for e in rows if e["time"] > cutoff]
    receipt = next(e for e in before if e["time"] == cutoff)
    sha = receipt.get("approved")
    merged = next((e["head"] for e in after if "head" in e), None)
    revert = next((e for e in after if "reverts" in e), {})
    issue = next((e for e in after if "build" in e), {})
    return (
        match(sha, record["source"]["commit"]),
        match(sha, merged),
        match(sha, revert.get("reverts")),
        match(merged, revert.get("reverts")),
        match(issue.get("url"), revert.get("cites")),
    )


def chronology(rows):
    for e in rows:
        if e["time"] == last["time"]:
            print("---- final approval ----")
        print(e["time"], e["note"], *(e[k] for k in
              ("by", "approved", "head", "build", "reverts", "cites") if k in e))
    print("Source at", record["source"]["commit"], record["source"]["note"])


if __name__ == "__main__":
    hidden = [e.copy() for e in events]
    del hidden[events.index(last)]["approved"]
    for name, rows in [("Chronology", events), ("Chronology with one SHA hidden", hidden)]:
        print(name)
        chronology(rows)
        print()

    print("A = approval SHA, S = test revision, H = merged PR head, R = revert target")
    print("Final column compares revert citation with issue URL")
    print(f"{'Evidence':20} {'A=S':11} {'A=H':11} {'A=R':11} {'H=R':11} cites issue")
    for name, rows, receipt, expected in [
        ("First", events, first, "different"),
        ("Final", events, last, "yes"),
        ("Final, hidden", hidden, last, "unknown"),
    ]:
        result = audit(rows, receipt["time"])
        assert result == (expected, expected, expected, "yes", "yes")
        print(f"{name:20}", *(f"{v:11}" for v in result[:-1]), result[-1])
    # The future cannot supply missing approval evidence.
    prefix = [e for e in events if e["time"] <= last["time"]]
    assert audit(prefix, last["time"]) == ("yes",) + ("unknown",) * 4
    # Constructed: a matching short prefix cannot substitute for a full SHA.
    changed = [e.copy() for e in events]
    changed[events.index(last)]["approved"] = last["approved"][:-1] + "0"
    assert audit(changed, last["time"])[:3] == ("different",) * 3
    print("Checks passed, including cutoff and constructed SHA mismatch")
