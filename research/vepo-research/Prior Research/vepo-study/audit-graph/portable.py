#!/usr/bin/env python3
"""Independent, read-only consistency audit of the retained independence capture."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys

R = Path(__file__).resolve().parent.parent
CAPTURE = R / "independence/capture.json"
SUMMARY = R / "independence/summary.json"
ROLES = ("watch", "plan", "docs", "handoff", "restart", "virtual")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=Path.cwd(), text=True).strip()


def main():
    cap, summary = json.loads(CAPTURE.read_text()), json.loads(SUMMARY.read_text())
    role_refs = ["ci66-" + x for x in ROLES]
    # Verify the pinned base and the original source data from Git's object database.
    base = cap["heads"][role_refs[0]]["base_oid"]
    assert git("cat-file", "-t", base) == "commit"
    base_toml = git("show", f"{base}:Cargo.toml")
    assert '[workspace]' in base_toml and '"crates/vepo-cli"' in base_toml

    ops = cap["operations"]
    control = Path(sys.argv[1]).resolve(strict=True)
    footprints = {}
    control_requeries = {}
    for ref in role_refs:
        head = cap["heads"][ref]
        assert head["base_oid"] == base
        inventory = ops[head["id"]]
        assert len(inventory) == head["ops"]
        # Re-read the immutable heads with the independent Slot-built Vepo binary.
        raw = subprocess.check_output([str(control), "diff", head["id"], "--ops-only"], text=True)
        listed = []
        for line in raw.splitlines()[1:]:
            match = re.fullmatch(r"  \[(T\d+)\] (.+?) :: (.+)", line)
            assert match, line
            listed.append((match.group(2), match.group(3)))
        assert listed == [(item["path"], item["key"]) for item in inventory]
        control_requeries[ref] = len(listed)
        footprints[ref] = {(item["path"], item["key"]) for item in inventory}
    pairs = list(itertools.combinations(role_refs, 2))
    path_pairs = sum(bool({x[0] for x in footprints[a]} & {x[0] for x in footprints[b]}) for a, b in pairs)
    key_pairs = sum(bool(footprints[a] & footprints[b]) for a, b in pairs)
    assert (path_pairs, key_pairs) == (0, 0)
    assert sum(len(ops[cap["heads"][ref]["id"]]) for ref in role_refs) == 53

    composition = cap["reviews"][cap["original_composition"]]
    assert composition["parent_count"] == len(role_refs) == len(composition["parents"])
    assert {p["id"] for p in composition["parents"]} == {cap["heads"][r]["id"] for r in role_refs}
    assert all(not p["altered"] and not p["dropped"] for p in composition["parents"])

    # Recompute selected test overlap independently from the saved selection evidence.
    tests = cap["check_selection"]["selections"]
    test_pairs = sum(bool(set(tests[a]["test"]) & set(tests[b]["test"])) for a, b in pairs)
    assert test_pairs == 3

    # Adversarial control: make one real operation identical across a pair.
    # The independent detector must reject the disjointness conclusion.
    mutated = dict((ref, set(value)) for ref, value in footprints.items())
    witness = next(iter(mutated[role_refs[0]]))
    mutated[role_refs[1]].add(witness)
    assert any(mutated[a] & mutated[b] for a, b in pairs), "negative control escaped detector"
    assert not any(footprints[a] & footprints[b] for a, b in pairs), "real data unexpectedly overlaps"

    # Ref logs chain, terminate at creation, and point at the summarized role heads.
    for ref in role_refs:
        events = cap["histories"][ref]["events"]
        assert events[0]["new_delta_id"] == cap["heads"][ref]["id"]
        for newer, older in zip(events, events[1:]):
            assert newer["old_delta_id"] == older["new_delta_id"]
        assert cap["histories"][ref]["starts_with_creation"]

    # Verify key limits in the report: this is a structural graph audit, not productivity.
    assert summary["projected_pair_density"]["keys"] == {"linked": 0, "possible": 15, "fraction": 0.0}
    assert summary["projected_pair_density"]["test_crates"] == {"linked": 3, "possible": 15, "fraction": 0.2}
    assert all(value is None for value in summary["unknown"].values())
    version = subprocess.check_output([str(control), "--version"], text=True).strip()
    binary_sha = hashlib.sha256(control.read_bytes()).hexdigest()
    print(json.dumps({"result": "PASS", "git_base": base, "git_show_workspace_members": "verified",
                      "control_version": version, "control_sha256": binary_sha,
                      "control_requeries": control_requeries,
                      "role_ops": 53, "disjoint_path_pairs": 15, "disjoint_key_pairs": 15,
                      "shared_test_pairs": test_pairs, "composition_parents_retained": 6,
                      "adversarial_overlap_detected": True,
                      "productivity_verdict": "undetermined; acceptance and cost receipts absent"}, indent=2))


if __name__ == "__main__":
    main()
