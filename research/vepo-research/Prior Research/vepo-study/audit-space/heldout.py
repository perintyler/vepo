#!/usr/bin/env python3
"""Native held-outs for observer identity and exact source equivalence."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from audit import ROOT, pilot


def verdicts(tables):
    return {
        name: {values: row["verdict"] for values, row in table.items()}
        for name, table in tables.items()
    }


def advance_verifier(fixture):
    path = fixture.root / "checks.py"
    old = path.read_text()
    marker = '    return "fail" if modern_wire and batches and streaming and not repaired else "pass"'
    assert old.count(marker) == 1
    path.write_text(old.replace(
        marker,
        '    if repaired and batches and fact("telemetry") == "on":\n'
        '        return "fail"\n'
        + marker,
    ))
    fixture.git("add", "checks.py")
    fixture.git("-c", "user.name=Independent Audit", "-c", "user.email=audit@example.invalid",
                "-c", "commit.gpgsign=false", "commit", "-qm", "advance trusted verifier")
    return fixture.git("rev-parse", "HEAD").stdout.strip()


def run(binary):
    scratch = Path(tempfile.mkdtemp(prefix="heldout-", dir=Path(__file__).resolve().parent))
    fixture = pilot.Fixture(binary, scratch)
    old_base = fixture.git_base
    old_axes = dict(fixture.ids)
    original = pilot.Experiment(fixture, "before")
    old_tables, _ = pilot.factor_tables(original)
    raw = pilot.mask("modern", "producer", "consumer", "repair", "telemetry")
    stale_view = original.view(raw)
    prior = original.checks(raw)
    assert prior["wire_compatibility"] == "pass" and prior["telemetry_feed"] == "unknown"

    new_base = advance_verifier(fixture)
    assert old_base != new_base
    for axis, old_id in old_axes.items():
        fixture.vepo("rebase", axis, "--onto", new_base)
        fixture.ids[axis] = fixture.head(axis)
        assert fixture.ids[axis] != old_id
    advanced = pilot.Experiment(fixture, "after")
    new_tables, _ = pilot.factor_tables(advanced)
    assert verdicts(old_tables) == verdicts(new_tables), "canonical witnesses must all agree"
    fresh_view = advanced.view(raw)
    fresh = advanced.checks(raw)
    assert stale_view.delta_id != fresh_view.delta_id and stale_view.facts == fresh_view.facts
    assert prior["wire_compatibility"] != fresh["wire_compatibility"] == "fail"
    old_result = fixture.vepo("check", stale_view.delta_id, exits=(2,))
    assert pilot.read_receipt(old_result.stdout) == prior
    assert pilot.projected_checks(new_tables, fresh_view.facts) == prior
    assert pilot.aggregate(prior.values()) == "unknown" and pilot.aggregate(fresh.values()) == "fail"

    alias_ref = "producer_alias"
    clean_alias = fixture.ids[alias_ref]
    marker_path = "extra-source.txt"
    fixture.vepo("edit", alias_ref, marker_path, "--stdin", "--expected-delta-id", clean_alias,
                 "--expected-digest", "<missing>", content="A divergent tracked source file.\n")
    moved_alias = fixture.head(alias_ref)
    assert moved_alias != clean_alias
    fixture.ids[alias_ref] = moved_alias
    alias_trial = pilot.Experiment(fixture, "divergent")
    alias_tables, alias_witnesses = pilot.factor_tables(alias_trial)
    assert verdicts(alias_tables) == verdicts(new_tables)
    pair = alias_trial.view(pilot.mask("producer", alias_ref))
    canonical = alias_trial.view(pilot.mask("producer"))
    assert canonical.fingerprint == pair.fingerprint
    result = fixture.vepo("read", pair.delta_id, marker_path, "--json")
    assert "A divergent tracked source file." in result.stdout
    absent = fixture.vepo("read", clean_alias, marker_path, "--json", exits=(1,))
    assert not absent.stdout
    assert "file not found" in absent.stderr
    report = {
        "runner": {"version": fixture.vepo("--version").stdout.strip(),
                   "sha256": sha256(binary.read_bytes()).hexdigest()},
        "old_base": old_base,
        "new_base": new_base,
        "scope_counterexample": {
            "mask": raw, "prior": prior, "fresh": fresh, "old_candidate": stale_view.delta_id,
            "fresh_candidate": fresh_view.delta_id, "matched_canonical_factor_rows": 34,
            "heldout_facts": fresh_view.facts,
        },
        "alias_counterexample": {
            "old_alias_head": clean_alias, "new_alias_head": moved_alias, "pair": pair.delta_id,
            "equal_projection_fingerprint": pair.fingerprint, "differing_tracked_path": marker_path,
            "alias_witnesses_passed": len(alias_witnesses["aliases"]),
        },
    }
    (scratch / "evidence.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"evidence": str(scratch / "evidence.json"), **report}, sort_keys=True))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, default=ROOT / "vepo")
    run(parser.parse_args().vepo.resolve())
