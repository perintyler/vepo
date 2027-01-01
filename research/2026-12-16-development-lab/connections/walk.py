"""Offline, constructed records. Run with no arguments or a node ID."""
import sys

# Each edit names one exact expression in this toy program.
edits = {
    "P1": ("raw or None", lambda raw: raw or None),
    "P2": ("raw", lambda raw: raw),
    "F1": ("n or 3", lambda n: n or 3),
    "F2": ("3 if n is None else n", lambda n: 3 if n is None else n),
}
rules = {"D1": (0, 3), "D2": (None, 3)}  # input, original expected result
corrected = {"D1": 0, "D2": 3}
notes = {
    "D1": "Zero retries means inherit.",
    "D2": "Omitted count means inherit.",
    "T7": "Implement the fallback per the linked rule.",
    "A8": "Use truthiness to fold both cases into one branch.",
    "S1": "archived",
    "S2": "current",
    "R11": "Zero retries on legacy jobs approved.",
    "R12": "Inherited limit approved.",
    "R13": "Missing option should never force zero retries. Approved.",
}
notes.update({key: expr for key, (expr, _) in edits.items()})
# Foreign keys. The approval's scope is exactly the run it cites.
links = {
    ("T7", "rule"): "D1",
    ("A8", "ticket"): "T7",
    ("F1", "turn"): "A8",
    ("S1", "parser"): "P1", ("S1", "fallback"): "F1",
    ("S2", "parser"): "P2", ("S2", "fallback"): "F1",
    ("C4", "state"): "S1", ("C4", "asserts"): "D1",
    ("C5", "state"): "S2", ("C5", "asserts"): "D1",
    ("C6", "state"): "S2", ("C6", "asserts"): "D2",
    ("R11", "cites"): "C4", ("R12", "cites"): "C5", ("R13", "cites"): "C6",
}


def run(parser, fallback, raw):
    return edits[fallback][1](edits[parser][1](raw))


# Capture observations once. Removing evidence must not change history.
observations = {}
for check in ("C4", "C5", "C6"):
    state = links[check, "state"]
    raw, expected = rules[links[check, "asserts"]]
    actual = run(links[state, "parser"], links[state, "fallback"], raw)
    observations[check] = actual
    notes[check] = f"expected {expected}, observed {actual}"
    assert actual == expected


def decide(db, target="S2"):
    """Project receipt rows. Missing relationships remain unknown."""
    rows = []
    for review in ("R11", "R12", "R13"):
        check = db.get((review, "cites"))
        state = db.get((check, "state"))
        rule = db.get((check, "asserts"))
        if state and state != target:
            action = "archive"
        elif not (rule and state):
            action = "unknown"
        elif rules[rule][1] == corrected[rule]:
            action = "retain"
        elif observations[check] != corrected[rule]:
            action = "reopen"
        else:
            action = "recheck"
        rows.append((review, check, state, rule, observations.get(check), action))
    return rows


def explain(db):
    parser, fallback = db.get(("S2", "parser")), db.get(("S2", "fallback"))
    turn = db.get((fallback, "turn"))
    ticket = db.get((turn, "ticket"))
    reason = "D1" if db.get((ticket, "rule")) == "D1" else "unknown"
    if not (parser and fallback):
        return "unknown", reason
    mismatch = run(parser, fallback, rules["D1"][0]) != corrected["D1"]
    fixed = all(run(parser, "F2", x) == corrected[k] for k, (x, _) in rules.items())
    return (f"{fallback}->F2" if mismatch and fixed else "unresolved"), reason


def show(node):
    print(node, notes[node])
    for (src, relation), dst in links.items():
        if node in (src, dst):
            other = src if node == dst else dst
            print(f"  {src} --{relation}--> {dst}    {other} = {notes[other]}")


def demo():
    print("D1 changes from 0 -> 3 to 0 -> 0. D2 remains None -> 3.")
    print("review check state rule observed action")
    rows = decide(links)
    for row in rows:
        print(*row)
    assert [r[-1] for r in rows] == ["archive", "reopen", "retain"]
    hits = [key for key, text in notes.items()
            if key.startswith("R") and "zero retries" in text.lower()]
    print("Review text containing 'zero retries':", *hits)
    assert hits == ["R11", "R13"]
    print("\nHand-written table (review, state, rule, observed)")
    receipts = [("R11", "S1", "D1", 3), ("R12", "S2", "D1", 3), ("R13", "S2", "D2", 3)]
    assert receipts == [(r, s, d, n) for r, _, s, d, n, _ in rows]
    stale = [r for r, s, d, n in receipts if s == "S2" and n != corrected[d]]
    print("Reopen:", *stale)
    assert stale == ["R12"]

    print("\nReplay with inputs [0, None], corrected expectation [0, 3]")
    for parser in ("P1", "P2"):
        for fallback in ("F1", "F2"):
            out = [run(parser, fallback, raw) for raw in (0, None)]
            print(parser, fallback, out)
            assert (out == [0, 3]) == ((parser, fallback) == ("P2", "F2"))

    print("\nRemove one link                R11     R12     R13     S2 repair   F1 reason in S2")
    for edge in [None, *links]:
        db = links.copy()
        label = "intact"
        if edge:
            label = f"{edge[0]} {edge[1]} {db.pop(edge)}"
        actions = [row[-1] for row in decide(db)]
        repair, reason = explain(db)
        print(f"{label:30} {actions[0]:7} {actions[1]:7} {actions[2]:7} {repair:11} {reason}")
        assert (actions[1] == "unknown") == (edge in [
            ("R12", "cites"), ("C5", "state"), ("C5", "asserts")])
        assert (actions[0] == "unknown") == (edge in [
            ("R11", "cites"), ("C4", "state")])
        assert (actions[2] == "unknown") == (edge in [
            ("R13", "cites"), ("C6", "state"), ("C6", "asserts")])
        assert (repair == "unknown") == (edge in [("S2", "parser"), ("S2", "fallback")])
        assert (reason == "unknown") == (edge in [
            ("S2", "fallback"),
            ("T7", "rule"), ("A8", "ticket"), ("F1", "turn")])

    swapped = {**links, ("R12", "cites"): "C6", ("R13", "cites"): "C5"}
    wrong = [r[0] for r in decide(swapped) if r[-1] == "reopen"]
    assert wrong == ["R13"]
    print("\nSwap two valid citations. Misleading recommendation:", *wrong)
    print("PASS including reproduction of the false recommendation")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        demo()
    elif len(sys.argv) == 2 and sys.argv[1] in notes:
        show(sys.argv[1])
    else:
        sys.exit("Choose one of " + " ".join(notes))
