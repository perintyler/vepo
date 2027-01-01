"""Replay one decision on annotated assertions. Run from any directory."""
import argparse
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
BEFORE = "f3ac4b87f3461dd37522e648d313987b5fd65a66"
AFTER = "7aa37cf0d0181c7ed292ff013379da3d427f90ce"
TEST = "crates/vepo-cli/tests/slot_index.rs"
HEAD = "crates/vepo-project/src/slot_head.rs"
LEASE = "crates/vepo-cli/src/lease.rs"
SPEC = "docs/INTERFACE_SPEC.md"

# Constructed situations. capture=verified concerns all staged paths.
# For different bytes, 'on' saves working bytes only. The gate models only
# the private index check. Other release failures remain possible.
CASES = {
    "rename": dict(ready=True, discard=False, stage="matches", capture="verified"),
    "ignored": dict(ready=True, discard=False, stage="matches", capture="omitted"),
    "off": dict(ready=True, discard=False, stage="matches", capture="off"),
    "partial": dict(ready=True, discard=False, stage="different", capture="on"),
    "partial-off": dict(ready=True, discard=False, stage="different", capture="off"),
    "locked": dict(ready=False, discard=False, stage="unknown", capture="off"),
    "explicit": dict(ready=True, discard=True, stage="different", capture="on"),
    "locked-explicit": dict(ready=False, discard=True, stage="unknown", capture="on"),
}

# Each prior claim expects blocking in its scope. The normative requirement
# also reaches a new situation for which the old CLI had no flag.
CLAIMS = [
    ("Any staged changes stop release", "instruction", "README.md", 29, 29,
     "If a native Slot has staged changes, release stops", {"discard": False}),
    ("Refuse after git mv", "test", TEST, 160, 161,
     'repo.refused(&a, &[]);', {"stage": "matches", "capture": "verified"}),
    ("Protect partial staging", "test", TEST, 101, 106,
     'repo.refused(&a, &[]).contains', {"stage": "different", "discard": False}),
    ("Block on index lock", "test", TEST, 146, 149,
     'repo.refused(&a, &["--no-capture"])', {"ready": False, "discard": False}),
    ("Refuse or quarantine loss of staged-only bytes", "requirement", SPEC, 685, 685,
     "if staged-only index / private commit state would be lost", {"stage": "different"}),
]


def matches(case, scope):
    return all(case[k] == v for k, v in scope.items())


def gate(rules, case):
    outcomes = {rule['gate'] for rule in rules if matches(case, rule['when'])}
    return outcomes.pop() if outcomes in ({"pass"}, {"block"}) else "unknown"


def preview(policy):
    for label, kind, path, start, end, anchor, scope in CLAIMS:
        groups = {"keep": [], "replace": [], "ask": []}
        for name, case in CASES.items():
            if not matches(case, scope):
                continue
            before = gate(policy["old"], case) if not case["discard"] else "new"
            after = gate(policy["edit"], case)
            if before not in ("block", "new") or after == "unknown":
                result = "ask"
            elif after == "block":
                result = "keep"
            elif kind == "requirement" or before == "new":
                result = "ask"
            else:
                result = "replace"
            groups[result].append(name)
        if not any(groups.values()):
            raise ValueError(f"Unrepresented scope for {label}")
        yield label, groups


def excerpt(rev, path, start, end):
    source = subprocess.check_output(["git", "show", f"{rev}:{path}"], text=True)
    return "\n".join(source.splitlines()[start - 1:end])


def evidence():
    """Optional read-only comparison with the pinned Git objects."""
    print(f"Vepo {BEFORE} -> {AFTER}")
    for label, _, path, start, end, anchor, _ in CLAIMS:
        old = excerpt(BEFORE, path, start, end)
        new = excerpt(AFTER, path, start, end)
        if anchor not in old:
            raise ValueError(f"Missing prior assertion for {label}")
        print(f"\n{path}:{start}-{end}  {label}\n{old}")
        print("Same lines after edit" if old == new else "After edit\n" + new)
    for rev, path, start, end in [
        (BEFORE, HEAD, 164, 167), (AFTER, HEAD, 343, 347),
        (AFTER, LEASE, 2597, 2603), (AFTER, LEASE, 2618, 2619),
        (AFTER, TEST, 265, 271), (AFTER, TEST, 326, 334),
        (AFTER, TEST, 363, 368),
    ]:
        print(f"\n{rev[:7]} {path}:{start}-{end}\n{excerpt(rev, path, start, end)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", action="store_true")
    parser.add_argument("--decision", type=Path, default=HERE / "decision.json")
    args = parser.parse_args()
    if args.evidence:
        evidence()
    else:
        policy = json.loads(args.decision.read_text())
        print("Constructed cases for the native Slot staged-index gate")
        for name, case in CASES.items():
            old = "new flag" if case["discard"] else gate(policy["old"], case)
            print(f"{name:16} {old:9} -> {gate(policy['edit'], case):7} {case}")
        for claim, (label, groups) in zip(CLAIMS, preview(policy)):
            print(f"\n{claim[2]}:{claim[4]}  {label}")
            for result, names in groups.items():
                if names:
                    print(f"  {result:8} {', '.join(names)}")
