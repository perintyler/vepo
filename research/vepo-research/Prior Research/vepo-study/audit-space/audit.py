#!/usr/bin/env python3
"""Independently validate archived pilot data and fuzz the separator evaluator."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import shutil
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
SPACE = ROOT / "space"
RUN = SPACE / "run-03"
ARCHIVE = RUN / "evidence.json"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SPACE))
import pilot

AXES = ("modern", "legacy", "producer", "producer_alias", "consumer", "repair", "adapter", "telemetry")
DEFAULT = dict(wire="v1", producer="off", consumer="off", repair="off", adapter="off", telemetry="off")
EDITS = (("wire", "v2"), ("wire", "legacy"), ("producer", "on"), ("producer", "on"),
         ("consumer", "on"), ("repair", "on"), ("adapter", "on"), ("telemetry", "on"))
ORDERING = ("pass", "unknown", "fail")


def lexical_worst(verdicts):
    if "fail" in verdicts:
        return "fail"
    if "unknown" in verdicts:
        return "unknown"
    return "pass"


def truth(facts):
    v2 = facts["wire"] == "v2"
    on = {fact for fact, value in facts.items() if value == "on"}
    bad_wire = v2 and {"producer", "consumer"} <= on and "repair" not in on
    return {
        "wire_compatibility": "fail" if bad_wire else "pass",
        "adapter_requirement": "fail" if "adapter" in on and not v2 else "pass",
        "telemetry_feed": "unknown" if {"consumer", "telemetry"} <= on else "pass",
    }


def expected(mask):
    facts = dict(DEFAULT)
    if mask & 3 == 3:
        return {}, {}, "conflict"
    for index, (fact, value) in enumerate(EDITS):
        if mask & (1 << index):
            facts[fact] = value
    verdicts = truth(facts)
    return facts, verdicts, lexical_worst(verdicts.values())


def digest(facts):
    return sha256(json.dumps(facts, sort_keys=True).encode()).hexdigest()


def verify_archive():
    evidence = json.loads(ARCHIVE.read_text())
    observation = json.loads((SPACE / "observations.json").read_text())
    for key, path in {
        "binary_sha256": ROOT / "vepo",
        "oracle_evidence_sha256": ARCHIVE,
        "pilot_sha256": SPACE / "pilot.py",
        "verifier_sha256": SPACE / "checks.py",
    }.items():
        assert observation[key] == sha256(path.read_bytes()).hexdigest()
    for key in ("axis_delta_ids", "factor_tables", "format_version", "git_base", "mask_bits",
                "sentinels", "structural_witnesses", "summary", "vepo_version"):
        assert evidence[key] == observation[key]
    ids = evidence["axis_delta_ids"]
    dbpath = RUN / "fixture" / ".vepo" / "vepo.db"
    copied_db = Path(__file__).resolve().parent / dbpath.name
    shutil.copyfile(dbpath, copied_db)
    shutil.copyfile(dbpath.with_suffix(".db-wal"), copied_db.with_suffix(".db-wal"))
    db = sqlite3.connect(copied_db.as_uri() + "?mode=ro", uri=True)
    deltas = dict(
        (delta, (json.loads(base), json.loads(operations), json.loads(conflicts)))
        for delta, base, operations, conflicts in db.execute(
            "select id, base_json, ops_json, conflicts_json from deltas"
        )
    )
    parents = {}
    for delta, parent in db.execute("select delta_id, parent_id from delta_parents order by ord"):
        parents.setdefault(delta, []).append(parent)
    refs = dict(db.execute("select name, delta_id from refs"))
    assert set(ids) == {"fixture-base", *AXES}
    assert all(refs[name] == delta for name, delta in ids.items())
    assert dict(evidence["mask_bits"]) == {key: 1 << bit for bit, key in enumerate(AXES)}
    commit = subprocess.check_output(
        ["git", "-C", str(RUN / "fixture"), "rev-parse", "HEAD"], text=True
    ).strip()
    assert commit == evidence["git_base"]
    assert (RUN / "fixture" / "checks.py").read_bytes() == (SPACE / "checks.py").read_bytes()

    def validate_projection(delta_id, facts):
        base, operations, conflicts = deltas[delta_id]
        assert base["git_oid"] == commit and not conflicts
        changed = {key: value for key, value in facts.items() if DEFAULT[key] != value}
        assert len(operations) == len(changed)
        for operation in operations:
            fact = Path(operation["path"]).stem
            assert operation["path"] == f"facts/{fact}.txt"
            assert operation["op"]["kind"] == "replace_anchor"
            assert operation["op"]["target"] == f"state={DEFAULT[fact]}\n"
            assert operation["op"]["replacement"] == f"state={changed.pop(fact)}\n"
        assert not changed

    outcomes = Counter()
    state_outcomes = {}
    oracle = evidence["oracle_rows"]
    assert len(oracle) == 256
    for mask, row in enumerate(oracle):
        selected = [name for index, name in enumerate(AXES) if mask & (1 << index)]
        assert row["mask"] == mask and row["selected"] == selected
        delta_id = row["delta_id"]
        if len(selected) > 1:
            assert refs[f"oracle-{mask:03}"] == delta_id
            assert parents[delta_id] == [ids[name] for name in selected]
        else:
            assert delta_id == ids[selected[0] if selected else "fixture-base"]
        facts, verdicts, outcome = expected(mask)
        assert (row["facts"], row["verdicts"], row["outcome"]) == (facts, verdicts, outcome)
        base, _, conflicts = deltas[delta_id]
        assert base["git_oid"] == commit
        assert conflicts == row["conflicts"]
        if outcome == "conflict":
            assert row["fingerprint"] is None and len(conflicts) == 1
            conflict = conflicts[0]
            assert conflict["path"] == "facts/wire.txt"
            assert [side["delta_id"] for side in conflict["sides"]] == [ids["modern"], ids["legacy"]]
        else:
            validate_projection(delta_id, facts)
            assert row["fingerprint"] == digest(facts)
            assert state_outcomes.setdefault(row["fingerprint"], outcome) == outcome
        outcomes[outcome] += 1

    summary = evidence["summary"]
    assert dict(outcomes) == summary["separator"]["mask_outcomes"]
    assert dict(Counter(state_outcomes.values())) == summary["separator"]["source_outcomes"]

    factor_points = set()
    demands = set()
    for name, factor in evidence["factor_tables"].items():
        scope = factor["scope"]
        observed = set()
        for row in factor["rows"]:
            mask = row["mask"]
            expected_facts, expected_verdicts, _ = expected(mask)
            assert tuple(row["values"]) == tuple(expected_facts[field] for field in scope)
            assert row["verdict"] == expected_verdicts[name]
            if mask.bit_count() < 2:
                assert row["delta_id"] == oracle[mask]["delta_id"]
            else:
                assert refs[f"projection-{mask:03}"] == row["delta_id"]
            validate_projection(row["delta_id"], expected_facts)
            observed.add(tuple(row["values"]))
            demands.add(mask)
            factor_points.add((name, tuple(row["values"])))
        domains = [sorted({row["facts"][field] for row in oracle if row["facts"]}) for field in scope]
        assert observed == set(product(*domains))
    assert len(factor_points) == summary["projection"]["predicate_calls"] == 34
    assert len(demands) == summary["projection"]["vepo_check"] == 29

    bounded = evidence["bounded_experiment_rows"]
    assert len({row["mask"] for row in bounded}) == len(bounded) == 37
    assert len(oracle) - len(bounded) == summary["bounded_experiment"]["untested_subsets"]
    for row in bounded:
        expected_facts, expected_verdicts, outcome = expected(row["mask"])
        assert row["outcome"] == outcome and row["verdicts"] == expected_verdicts
        assert row["check_outcome"] == ("inconclusive" if outcome in ("unknown", "conflict") else outcome)
        if outcome == "conflict":
            assert row["candidate_id"] is None
        else:
            validate_projection(row["candidate_id"], expected_facts)

    assert Counter(row["outcome"] for row in bounded) == summary["bounded_experiment"]["mask_outcomes"]
    print(json.dumps({"archive_sha256": sha256(ARCHIVE.read_bytes()).hexdigest(), "base": commit,
                      "archive": str(ARCHIVE), "masks": dict(outcomes), "states": len(state_outcomes),
                      "factor_points": len(factor_points), "bounded_candidates": len(bounded)}, sort_keys=True))


def fuzz_separator():
    rng = random.Random(43891624)
    variable_names = tuple(DEFAULT)
    original_domains, original_scopes, original_order = pilot.DOMAINS, pilot.SCOPES, pilot.ORDER
    tested = 0
    try:
        for case in range(300):
            pilot.ORDER = tuple(rng.sample(variable_names, k=len(variable_names)))
            pilot.SCOPES = {f"predicate_{index}": tuple(rng.sample(variable_names, k=rng.randint(1, 6)))
                            for index in range(case % 8)}
            tables = {}
            for name, scope in pilot.SCOPES.items():
                tuples = product(*(pilot.DOMAINS[field] for field in scope))
                tables[name] = {values: {"verdict": rng.choice(ORDERING)} for values in tuples}
            raw_outcomes, distinct = Counter(), {}
            for raw in range(256):
                facts, _, status = expected(raw)
                if status == "conflict":
                    raw_outcomes["conflict"] += 1
                    continue
                factor_verdicts = [tables[name][tuple(facts[field] for field in scope)]["verdict"]
                                   for name, scope in pilot.SCOPES.items()]
                status = lexical_worst(factor_verdicts)
                raw_outcomes[status] += 1
                distinct[tuple(sorted(facts.items()))] = status
            result = pilot.eliminate(tables)
            assert result["mask_outcomes"] == dict(raw_outcomes), case
            assert result["source_outcomes"] == dict(Counter(distinct.values())), case
            tested += len(distinct)
    finally:
        pilot.DOMAINS, pilot.SCOPES, pilot.ORDER = original_domains, original_scopes, original_order
    print(json.dumps({"random_factor_models": 300, "clean_assignments_checked": tested,
                      "raw_assignments_checked": 300 * 256}, sort_keys=True))


if __name__ == "__main__":
    verify_archive()
    fuzz_separator()
