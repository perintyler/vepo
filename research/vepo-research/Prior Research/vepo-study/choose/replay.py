#!/usr/bin/env python3
"""Replay exact archived receipts one selected request at a time."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict, replace
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from random import Random
from statistics import mean

from selector import (
    ALL, AXES, BITS, CANONICAL, CLEAN, FIXTURE_PIN, SCOPES, Pin, Plan, Query, Receipt,
    fields, focus_for, next_query,
)


ROOT = Path(__file__).resolve().parent.parent
CHECKPOINTS = (1, 2, 4, 8, 12, 20, 29, 37)


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


class Archive:
    def __init__(self):
        root = ROOT / "space"
        observations = loads((root / "observations.json").read_text())
        archive = (root / "run-03" / "evidence.json").read_bytes()
        digest = sha256(archive).hexdigest()
        require(digest == observations["oracle_evidence_sha256"], "archive checksum differs")
        verifier = sha256((root / "checks.py").read_bytes()).hexdigest()
        require(verifier == observations["verifier_sha256"], "verifier checksum differs")
        record = loads(archive)
        require(record["format_version"] == 1, "unexpected archive schema")
        require(record["mask_bits"] == BITS, "axis order differs")
        require(record["axis_delta_ids"] == observations["axis_delta_ids"], "axes differ")
        require(record["git_base"] == observations["git_base"], "base differs")
        require(record["vepo_version"] == observations["vepo_version"], "runner differs")
        axes = record["axis_delta_ids"]
        self.pin = Pin(
            record["git_base"], tuple((name, axes[name]) for name in (
                "fixture-base", *(name for name, *_ in AXES)
            )), verifier, observations["binary_sha256"],
        )
        require(self.pin == FIXTURE_PIN, "fixture is outside the admitted scope")
        self.digest = digest
        self._rows = {row["mask"]: row for row in record["oracle_rows"]}
        require(
            len(record["oracle_rows"]) == len(self._rows) == len(ALL)
            and self._rows.keys() == set(ALL), "incomplete exhaustive rows"
        )

    def identities(self):
        return {mask: self._rows[mask]["delta_id"] for mask in CLEAN}

    def reveal(self, query):
        row = self._rows[query.mask]
        require(
            not row["conflicts"] and row["facts"] == fields(query.mask),
            f"composition identity differs at {query.mask}",
        )
        require(set(row["verdicts"]) == set(SCOPES), "incomplete exact verdicts")
        return Receipt(
            self.pin, query, row["delta_id"], tuple(row["verdicts"][name] for name in query.checks),
        )

    def audit(self, assertions):
        for mask, claim in assertions.items():
            if claim == "unobserved":
                continue
            require(self._rows[mask]["outcome"] == claim, f"false claim at {mask}: {claim}")

    def checked_pass(self, mask):
        exact = self.reveal(Query(mask, tuple(SCOPES)))
        require(set(exact.verdicts) == {"pass"}, f"recommended mask {mask} did not pass")
        return {"mask": mask, "exact_delta_id": exact.delta_id, "extra_requests": 1, "extra_predicates": len(SCOPES)}


def replay(archive, goal, policy, seed=0):
    plan = Plan(
        archive.pin, archive.identities(), share=policy != "exact_goal_first"
    )
    focus = focus_for(goal)
    classifications = []
    requests = []
    points = {}
    predicates = 0
    first_pass = None
    first_complete = None
    random = Random(seed)
    for step in range(1, CHECKPOINTS[-1] + 1):
        query = next_query(plan, archive.pin, focus, policy, random)
        if query is not None:
            receipt = archive.reveal(query)
            require(plan.accept(archive.pin, query, receipt), "selected receipt was rejected")
            predicates += len(query.checks)
            requests.append({"query": asdict(query), "delta_id": receipt.delta_id,
                             "verdicts": receipt.verdicts})
        assertions = {mask: plan.classify(mask, archive.pin) for mask in ALL}
        classifications.append(assertions)
        goal_results = Counter(assertions[mask] for mask in focus)
        if first_pass is None and goal_results["pass"]:
            mask = min(mask for mask in focus if assertions[mask] == "pass")
            first_pass = {"requests": len(requests), "mask": mask}
        if first_complete is None and not goal_results["unobserved"]:
            first_complete = len(requests)
        if step in CHECKPOINTS:
            points[step] = {
                "requests": len(requests), "predicates": predicates,
                "focus": dict(goal_results),
                "resolved_unique_clean": sum(assertions[mask] != "unobserved" for mask in CANONICAL),
            }
    for assertions in classifications:
        archive.audit(assertions)
    if first_pass is not None:
        first_pass |= archive.checked_pass(first_pass["mask"])
    return {
        "checkpoints": points, "first_pass": first_pass, "all_focus_classified": first_complete,
        "resolved_focus_area_first_12": sum(
            sum(claims[mask] != "unobserved" for mask in focus)
            for claims in classifications[:12]
        ),
        "queries": requests,
    }


def adversaries(archive, heldout):
    pin = archive.pin
    plan = Plan(pin, archive.identities())
    query = Query(0, tuple(SCOPES))
    receipt = archive.reveal(query)
    for wrong in (
        replace(receipt, delta_id="wrong"),
        replace(receipt, query=replace(query, checks=("telemetry_feed",))),
        replace(receipt, verdicts=("pass", "fail")),
        replace(receipt, verdicts=("pass", "missing", "pass")),
        replace(receipt, pin=replace(pin, generation=1)),
    ):
        require(not plan.accept(pin, query, wrong), "malformed receipt accepted")
        require(not plan.evidence, "malformed receipt populated evidence")
    require(plan.accept(pin, query, receipt), "valid receipt rejected")
    require(plan.classify(0, pin) == "pass", "base should pass")
    require(plan.audit_exact(pin, receipt), "matching exact audit rejected")
    contradiction = replace(receipt, verdicts=("pass", "fail", "pass"))
    require(not plan.audit_exact(pin, contradiction), "factor disagreement accepted")
    require(plan.classify(0, pin) == "unobserved", "disagreement left a stale certificate")
    case = heldout["scope_counterexample"]
    alias = heldout["alias_counterexample"]
    changed = (
        replace(pin, base=heldout["new_base"]),
        replace(pin, generation=1),
        replace(pin, verifier="new-verifier"),
        replace(pin, runner="new-runner"),
        replace(pin, ordered_axes=tuple(reversed(pin.ordered_axes))),
        replace(pin, ordered_axes=tuple(
            (name, alias["new_alias_head"] if name == "producer_alias" else identity)
            for name, identity in pin.ordered_axes
        )),
    )
    for other in changed:
        old = Plan(pin, archive.identities())
        require(old.accept(pin, query, receipt), "failed to seed target-change trial")
        require(old.classify(0, other) == "unobserved", "stale verdict survived movement")
        require(not old.accept(other, query, receipt), "stale receipt accepted in flight")
        require(old.classify(3, other) == "unobserved", "stale structure survived movement")
        require(next_query(old, other, focus_for("map"), "adaptive") is None,
                "stale plan supplied a query")
        require(old.classify(0, pin) == "unobserved", "old generation revived after drift")
        fresh = Plan(other, archive.identities())
        require(not fresh.share, "moved world activated old projection")

    # The independent archive gives the new candidate and verifier observation.
    # Replay its exact result without supplying that fresh row to the old plan.
    moved = changed[0]
    mask = case["mask"]
    exact = Plan(moved, {mask: case["fresh_candidate"]})
    request = Query(mask, tuple(SCOPES))
    prior = tuple(case["prior"][name] for name in SCOPES)
    fresh = tuple(case["fresh"][name] for name in SCOPES)
    require(exact.classify(mask, moved) == "unobserved", "uncertified moved verdict")
    require(not exact.accept(
        moved, request, Receipt(pin, request, case["old_candidate"], prior)
    ), "cross-target evidence accepted")
    require(exact.accept(
        moved, request, Receipt(moved, request, case["fresh_candidate"], fresh)
    ), "fresh exact receipt rejected")
    require(exact.classify(mask, moved) == "fail", "fresh failure was missed")
    require(exact.classify(mask | BITS["producer_alias"], moved) == "unobserved",
            "alias inferred from fresh exact receipt")
    drop_scope = sum(BITS[name] for name in ("modern", "producer", "consumer"))
    repaired = drop_scope | BITS["repair"]
    unavailable = repaired | BITS["telemetry"]
    verdicts = {}
    for candidate, expected in ((drop_scope, "fail"), (repaired, "pass"), (unavailable, "unknown")):
        exact_query = Query(candidate, tuple(SCOPES))
        entry = Plan(pin, {candidate: archive.identities()[candidate]}, share=False)
        require(entry.accept(pin, exact_query, archive.reveal(exact_query)), "exact receipt rejected")
        observed = entry.classify(candidate, pin)
        require(observed == expected, f"expected {expected} at {candidate}")
        verdicts[candidate] = observed
    return {
        "bad_receipts_rejected": 5,
        "target_changes_rejected": len(changed),
        "exact_factor_disagreement_invalidates": True,
        "native_scope_counterexample_mask": mask,
        "post_move_exact_outcome": exact.classify(mask, moved),
        "same_projection_alias_certificate": "unobserved",
        "repair_and_unknown_exact": verdicts,
    }


def main(heldout_path):
    archive = Archive()
    heldout_bytes = heldout_path.read_bytes()
    outputs = {
        "archive_sha256": archive.digest, "pin": asdict(archive.pin),
        "native_heldout_sha256": sha256(heldout_bytes).hexdigest(),
        "adversaries": adversaries(archive, loads(heldout_bytes)), "goals": {},
    }
    for goal in ("map", "release", "instrumented"):
        results = {}
        outputs["goals"][goal] = results
        for policy in ("adaptive", "coverage", "fixed_projection", "exact_goal_first"):
            results[policy] = replay(archive, goal, policy)
        random_runs = [replay(archive, goal, "random_projection", seed) for seed in range(32)]
        results["random_projection"] = {
            "seeds": 32,
            "first_pass": [
                run["first_pass"]["requests"] if run["first_pass"] else None for run in random_runs
            ],
            "all_focus_classified": [run["all_focus_classified"] for run in random_runs],
            "resolved_focus_area_first_12": mean(
                run["resolved_focus_area_first_12"] for run in random_runs
            ),
            "mean_checkpoints": {
                step: {
                    "resolved_unique_clean": mean(
                        run["checkpoints"][step]["resolved_unique_clean"] for run in random_runs
                    ),
                    "predicates": mean(run["checkpoints"][step]["predicates"] for run in random_runs),
                    "focus": {
                        verdict: mean(run["checkpoints"][step]["focus"].get(verdict, 0)
                                      for run in random_runs)
                        for verdict in ("pass", "unknown", "fail", "unobserved")
                    },
                }
                for step in CHECKPOINTS
            },
        }
    print(dumps(outputs, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--native-heldout", type=Path,
        default=ROOT / "audit-space" / "heldout-aqg1geo7" / "evidence.json",
    )
    main(parser.parse_args().native_heldout)
