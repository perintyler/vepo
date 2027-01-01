"""Cross-check the planner by listing all orders, including rejected ones."""

import json
from itertools import permutations, product
from pathlib import Path
from plan import OPTIONS, SERVICES, plan

HERE = Path(__file__).resolve().parent
STRICT = (OPTIONS[0], ("strict",), ("strict",))
WIN = ("clean", "bridge", "bridge")
STALE = ("dual", "strict", "strict")


def exhaustive(records, options, final):
    # Independent enumeration, no planner functions or pruning. Check
    # the observed model separately from what is knowable after omissions.
    for target in product(*options):
        for order in permutations(range(3)):
            snapshots = [tuple(target[i] if i in order[:k] else "old"
                               for i in range(3)) for k in range(4)]
            required = [(s, "delivery/1") for s in snapshots] + [(target, final)]
            gaps, failures = [], []
            for state, check in required:
                results = [r["result"] for r in records if
                           tuple(r["state"]) == state and r["check"] == check]
                if not results or len(set(results)) > 1:
                    gaps.append((state, check))
                elif results[0] == "fail":
                    failures.append((state, check))
            yield snapshots, gaps, failures


def check_case(name, records, expected, options=OPTIONS, final="wire/2"):
    result = plan(records, options, final)
    runs = list(exhaustive(records, options, final))
    valid = [(path, gaps) for path, gaps, failures in runs if not failures]
    ready = sum(not gaps for _, gaps in valid)
    status = "ready" if ready else ("untested" if valid else "impossible")
    assert status == expected == result["status"]
    if valid:
        selected = [s["state"] for s in result["path"]]
        missing = [(s["state"], c) for s in result["path"]
                   for c, v in s["checks"].items() if v != "pass"]
        assert (selected, missing) in valid
        assert len(missing) == result["gaps"] == min(len(g) for _, g in valid)
        action = " -> ".join(f"{SERVICES[i]}={b[i]}" for a, b in zip(selected, selected[1:])
                             for i in range(3) if a[i] != b[i])
        if missing:
            action = f"resolve {missing}"
    else:
        blockers = {(s["state"], c) for s in result["blocking_snapshots"]
                    for c, v in s["checks"].items() if v == "fail"}
        assert all(blockers.intersection(failures) for _, _, failures in runs)
        action = f"{len(blockers)} failed snapshots cover every order"
    counts = dict(ready=ready, untested=len(valid)-ready, rejected=len(runs)-len(valid))
    print(f"{name:21} {status:10} {ready:2}/{len(runs)} ready   {action}")
    return dict(options=options, final=final, enumeration=counts, answer=result)


def main():
    rows = [json.loads(line) for line in (HERE / "observations.jsonl").read_text().splitlines()]
    # A second specification uses format compatibility, independent of emit/read.
    oracle = {}
    for w, a, b in product(("old", "dual", "clean"), *[("old", "strict", "bridge")]*2):
        state = w, a, b
        oracle[state, "delivery/1"] = not ((w == "old" and "strict" in (a, b))
                                           or (w == "clean" and "old" in (a, b)))
        if "old" not in state:
            oracle[state, "wire/1"] = True
            oracle[state, "wire/2"] = w == "clean"
    assert len(rows) == len(oracle) == 43
    assert {(tuple(r["state"]), r["check"]): r["result"] == "pass" for r in rows} == oracle
    print("43 observed contracts match the independent specification.")
    # Every isolated upgrade passes delivery, yet their release violates v2.
    isolated = [("dual", "old", "old"), ("old", "bridge", "old"), ("old", "old", "bridge")]
    assert all(oracle[s, "delivery/1"] for s in isolated)
    assert not oracle[("dual", "bridge", "bridge"), "wire/2"]
    # Even every check at the same final snapshot can pass with no safe rollout.
    assert all(oracle[("clean", "strict", "strict"), c] for c in ("delivery/1", "wire/2"))

    def omit(state, check="wire/2"):
        return [r for r in rows if (tuple(r["state"]), r["check"]) != (state, check)]

    midway = omit(("old", "bridge", "bridge"), "delivery/1")
    conflict = rows + [dict(state=WIN, check="wire/2", result="fail")]
    cases = {
        "before": check_case("before", rows, "ready", STRICT, "wire/1"),
        "stale green only": check_case("stale green only", omit(STALE), "untested", STRICT),
        "strict readers": check_case("strict readers", rows, "impossible", STRICT),
        "allow bridges": check_case("allow bridges", rows, "ready"),
        "missing final check": check_case("missing final check", omit(WIN), "untested"),
        "missing prefix": check_case("missing prefix", midway, "untested"),
        "conflicting rerun": check_case("conflicting rerun", conflict, "untested"),
        "empty record": check_case("empty record", [], "untested"),
    }
    (HERE / "results.json").write_text(json.dumps(cases, indent=2) + "\n")


if __name__ == "__main__":
    main()
