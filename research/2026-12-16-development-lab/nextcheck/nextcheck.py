"""Offline two-edit replay. Run with --reveal to open the withheld observations."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

ARCHIVE = Path(__file__).resolve().parents[2] / "2026-12-16-behavior-pilot/out_field/hash.jsonl"
SHA = "1547e71f15d8d01d8423cd84b5c4c78629ba9bcbab3b819722317e7fae6c9758"
OUTCOMES = ("pass", "AttributeError")
VIEWS = ("base", "A", "B", "AB")
TESTS = {"test_trimmed_release_hash_from_" + kind + "_version"
         for kind in ("prehashed", "unhashed")}

# Review policies are supplied by the operator. Each is evaluated on every
# complete table consistent with the observations, allowing interactions.
def attribution(table):
    if table["A"] == "pass":
        return "no A failure to attribute"
    if table["base"] == "pass":
        return "flag A as a regression"
    return "track the failure as pre-existing"


def split(table):
    if table["B"] == "pass":
        return "advance B alone to wider testing"
    if table["AB"] == "pass":
        return "keep A with B for these tests"
    return "hold both"


def repair(table):
    if table["base"] != "pass" and table["B"] == "pass":
        return "credit B with restoring both tests on base"
    return "withhold repair claim"


def actions(known, policy):
    if not set(known) <= set(VIEWS) or any(x not in OUTCOMES for x in known.values()):
        raise ValueError("unsupported observation")
    missing = [v for v in VIEWS if v not in known]
    return sorted({policy({**known, **dict(zip(missing, row))})
                   for row in product(OUTCOMES, repeat=len(missing))})


def choose(known, policy, available):
    """Recommend only a comparison that guarantees a decision in one step."""
    branches = {}
    if len(actions(known, policy)) > 1:
        for v in available:
            if v not in known:
                branches[v] = {x: actions({**known, v: x}, policy) for x in OUTCOMES}
    worst = {v: max(map(len, outcomes.values())) for v, outcomes in branches.items()}
    choice = next((v for v, count in worst.items() if count == 1), None)
    return choice, worst, branches


def classify(row):
    tests = (row.get("observed") or {}).get("upstream") or {}
    if (row.get("executed") is True and row.get("expected")
            and row["expected"] == row.get("actual") and set(tests) == TESTS):
        for outcome in OUTCOMES:
            if all(value == outcome for value in tests.values()):
                return outcome
    return None


def reveal(known, policy, sequence, rows):
    state = known.copy()
    trace = []
    for view in sequence:
        outcome = classify(rows.get(view, {}))
        trace.append(f"{view}={outcome or 'inconclusive'}")
        if outcome is None:
            break
        state[view] = outcome
        left = actions(state, policy)
        if len(left) == 1:
            return " -> ".join(trace + left)
    return " -> ".join(trace + ["unresolved"])


def archive():
    raw = ARCHIVE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("archive changed")
    records = [d for d in map(json.loads, raw.splitlines())
               if d["method"] == "git" and d["attempt"] == 1]
    rows = {r["key"] or "base": r for r in records}
    if (set(rows) != set(VIEWS) or len(records) != len(VIEWS)
            or len({(d["base"], d["payload"]) for d in records}) != 1):
        raise ValueError("expected one matched set of four views")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reveal", action="store_true")
    args = parser.parse_args()
    # Planning does not need the archive. Check the transcript at reveal time.
    initial = {"A": "AttributeError", "AB": "pass"}
    print("Given", initial)
    plans = {}
    for policy in (attribution, split, repair):
        pick, worst, branches = choose(initial, policy, ["base", "B"])
        print(f"{policy.__name__}: worst actions left {worst}, pick {pick}")
        if pick:
            plans[policy] = pick
            for result, decision in branches[pick].items():
                print(f"  if {result} -> {decision[0]}")
    if args.reveal:
        rows = archive()
        if any(classify(rows[v]) != x for v, x in initial.items()):
            raise ValueError("initial transcript differs from archive")
        order = [v for v in rows if v not in initial]
        print("\nArchived Git attempt 1, stop at the first decision")
        for policy, pick in plans.items():
            print(policy.__name__)
            for name, views in [("chosen", [pick]), ("archive", order), ("reverse", order[::-1])]:
                print(f"  {name}: {reveal(initial, policy, views, rows)}")
        print("repair using archive order:", reveal(initial, repair, order, rows))
