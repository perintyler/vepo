#!/usr/bin/env python3
"""Compare local factor elimination with an exhaustive Vepo composition oracle."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from functools import lru_cache
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import re
import subprocess

from checks import CHECKS, DOMAINS, PREFIX, PRIORITY, aggregate


# Independent named Deltas in fixed compose order. The two producer proposals
# are independently authored histories with identical payloads.
AXES = {
    "modern": ("wire", "v2"),
    "legacy": ("wire", "legacy"),
    "producer": ("producer", "on"),
    "producer_alias": ("producer", "on"),
    "consumer": ("consumer", "on"),
    "repair": ("repair", "on"),
    "adapter": ("adapter", "on"),
    "telemetry": ("telemetry", "on"),
}
BITS = {name: 1 << index for index, name in enumerate(AXES)}
STATE_COUNT = 1 << len(AXES)
BOUNDED_BUDGET = 37
SCOPES = {
    "wire_compatibility": ("wire", "producer", "consumer", "repair"),
    "adapter_requirement": ("wire", "adapter"),
    "telemetry_feed": ("consumer", "telemetry"),
}
WITNESS_AXIS = {
    (field, value): name
    for name, (field, value) in AXES.items()
    if name != "producer_alias"
}
# Eliminate variables past their final use. This order keeps the separator at
# no more than three live variables in the fixture.
ORDER = ("adapter", "wire", "repair", "producer", "consumer", "telemetry")


def read_receipt(stdout):
    lines = [line[len(PREFIX):] for line in stdout.splitlines() if line.startswith(PREFIX)]
    require(len(lines) == 1, f"expected one check receipt in {stdout!r}")
    return json.loads(lines[0])


def mask(*names):
    return sum(BITS[name] for name in names)


def selected(raw):
    return [name for name in AXES if raw & BITS[name]]


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def execute(args, *, exits=(0,), env=None, content=None):
    result = subprocess.run(
        args, input=content, capture_output=True, text=True, env=env, timeout=90
    )
    if result.returncode not in exits:
        raise RuntimeError(
            f"{args!r} exited {result.returncode}\n{result.stdout}{result.stderr}"
        )
    return result


@dataclass
class View:
    delta_id: str
    conflicts: list = field(default_factory=list)
    facts: dict = field(default_factory=dict)

    @property
    def fingerprint(self):
        return None if self.conflicts else digest(self.facts)


class Fixture:
    def __init__(self, binary, output):
        self.binary = binary
        self.root = output / "fixture"
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith(("GIT_", "VEPO_"))
        }
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            VEPO_SKELETON_DIR=str(output / "native-slots"),
        )
        self.root.mkdir()
        (self.root / "facts").mkdir()
        for name, values in DOMAINS.items():
            (self.root / "facts" / f"{name}.txt").write_text(f"state={values[0]}\n")
        (self.root / "checks.py").write_bytes(Path(__file__).with_name("checks.py").read_bytes())
        (self.root / "vepo.toml").write_text('check_cmd = "python3 checks.py"\n')
        self.git("init", "-q", "--template=")
        self.git("add", "facts", "checks.py", "vepo.toml")
        self.git(
            "-c", "user.name=Vepo Space Fixture",
            "-c", "user.email=space@example.invalid",
            "-c", "commit.gpgsign=false", "commit", "-qm", "base",
        )
        self.git_base = self.git("rev-parse", "HEAD").stdout.strip()
        self.vepo("init")
        self.vepo("new", "fixture-base")
        self.ids = {"fixture-base": self.head("fixture-base")}
        for name, (field, value) in AXES.items():
            self.vepo("new", name, "-a", name)
            self.vepo(
                "edit", name, f"facts/{field}.txt", "--stdin",
                "--expected-delta-id", self.head(name), content=f"state={value}\n",
            )
            self.ids[name] = self.head(name)

    def git(self, *args):
        return execute(["git", "-C", str(self.root), *args], env=self.env)

    def vepo(self, *args, **kwargs):
        return execute(
            [str(self.binary), "-C", str(self.root), *args], env=self.env, **kwargs
        )

    def head(self, ref):
        data = self.vepo("op", "log", "--ref", ref, "-l", "1", "--json")
        (row,) = json.loads(data.stdout)
        return row["new_delta_id"]


class Experiment:
    """Measured exactly once per phase, with independent candidate refs."""

    def __init__(self, fixture, phase):
        self.fixture = fixture
        self.phase = phase
        self.views = {}
        self.counts = Counter()

    def command(self, *args, **kwargs):
        self.counts[f"vepo_{args[0]}"] += 1
        return self.fixture.vepo(*args, **kwargs)

    def view(self, raw):
        if raw in self.views:
            return self.views[raw]
        names = selected(raw)
        if not names:
            view = View(self.fixture.ids["fixture-base"])
        elif len(names) == 1:
            view = View(self.fixture.ids[names[0]])
        else:
            ref = f"{self.phase}-{raw:03}"
            inputs = [self.fixture.ids[name] for name in names]
            result = self.command(
                "compose", *inputs, "--as", ref, "--fail-on-conflict", exits=(0, 2)
            )
            (row,) = json.loads(
                self.command("op", "log", "--ref", ref, "-l", "1", "--json").stdout
            )
            view = View(row["new_delta_id"])
            if result.returncode == 2:
                view.conflicts = json.loads(
                    self.command("conflicts", view.delta_id, "--json").stdout
                )
                require(bool(view.conflicts), f"missing conflict objects for {ref}")
        if not view.conflicts:
            found = self.command("grep", view.delta_id, "^state=", "facts", "--max", "7").stdout
            for line in found.splitlines():
                parsed = re.fullmatch(r"\s*(?:\[Δ\] )?facts/(\w+)\.txt:1: state=(\w+)", line)
                require(parsed is not None, f"unexpected fact listing: {line!r}")
                name, value = parsed.groups()
                require(
                    name in DOMAINS and value in DOMAINS[name] and name not in view.facts,
                    f"unexpected or duplicate fact: {line!r}",
                )
                view.facts[name] = value
            require(view.facts.keys() == DOMAINS.keys(), f"incomplete facts for mask {raw}")
        self.views[raw] = view
        return view

    def checks(self, raw, names=tuple(CHECKS)):
        view = self.view(raw)
        require(not view.conflicts, f"check requested against conflicted mask {raw}")
        args = [] if tuple(names) == tuple(CHECKS) else ["--", *names]
        result = self.command("check", view.delta_id, *args, exits=(0, 1, 2))
        verdicts = read_receipt(result.stdout)
        require(verdicts.keys() == set(names), f"incomplete receipt for mask {raw}")
        require(
            result.returncode == {"pass": 0, "fail": 1, "unknown": 2}[aggregate(verdicts.values())],
            f"checker exit differs from receipt for mask {raw}",
        )
        self.counts["predicate_calls"] += len(verdicts)
        return verdicts

    def totals(self):
        clean = [view for view in self.views.values() if not view.conflicts]
        return dict(
            sorted((
                self.counts
                | {
                    "materialized_masks": len(self.views),
                    "distinct_delta_ids": len({view.delta_id for view in self.views.values()}),
                    "distinct_clean_sources": len({view.fingerprint for view in clean}),
                    "clean_views": len(clean),
                }
            ).items())
        )


def normalized(raw):
    fields = {name: values[0] for name, values in DOMAINS.items()}
    if raw & mask("modern", "legacy") == mask("modern", "legacy"):
        return None
    for name in selected(raw):
        fact, value = AXES[name]
        fields[fact] = value
    return fields


def witness(scope, values):
    return sum(BITS[WITNESS_AXIS[pair]] for pair in zip(scope, values) if pair in WITNESS_AXIS)


def factor_tables(trial):
    blocked = trial.view(mask("modern", "legacy"))
    require(
        [conflict["path"] for conflict in blocked.conflicts] == ["facts/wire.txt"],
        "the wire exclusion must be a first-class Vepo conflict",
    )
    aliases = [trial.view(raw) for raw in (
        mask("producer"), mask("producer_alias"), mask("producer", "producer_alias")
    )]
    require(
        len({view.delta_id for view in aliases}) == 3
        and len({view.fingerprint for view in aliases}) == 1
        and not any(view.conflicts for view in aliases),
        "alias witnesses differ in source content or collide in history",
    )
    tables = {name: {} for name in SCOPES}
    demands = defaultdict(dict)
    for name, scope in SCOPES.items():
        for values in product(*(DOMAINS[field] for field in scope)):
            demands[witness(scope, values)][name] = values
    for raw, requested in sorted(demands.items()):
        view = trial.view(raw)
        verdicts = trial.checks(raw, tuple(requested))
        for name, values in requested.items():
            observed = tuple(view.facts[field] for field in SCOPES[name])
            require(observed == values, f"witness for {name!r} has unexpected facts")
            tables[name][values] = {
                "mask": raw, "delta_id": view.delta_id, "verdict": verdicts[name],
            }
    structure = {"exclusion": asdict(blocked), "aliases": [asdict(view) for view in aliases]}
    return tables, structure


def projected_checks(tables, fields):
    return {
        name: tables[name][tuple(fields[field] for field in scope)]["verdict"]
        for name, scope in SCOPES.items()
    }


def eliminate(tables):
    # At each depth evaluate the factors that just became complete, and forget
    # variables that no unfinished factor needs. Terminal values remain
    # separate for normalized source counts and multiplicity-weighted masks.
    ends = {name: max(ORDER.index(field) for field in scope) for name, scope in SCOPES.items()}
    complete = [
        [name for name, ending in ends.items() if ending == depth]
        for depth in range(len(ORDER))
    ]
    frontiers = [
        tuple(field for field in ORDER[:depth]
              if any(field in SCOPES[name] and ending >= depth for name, ending in ends.items()))
        for depth in range(len(ORDER) + 1)
    ]

    @lru_cache(maxsize=None)
    def walk(depth, retained, verdict):
        if depth == len(ORDER):
            return Counter({verdict: 1}), Counter({verdict: 1})
        fields = dict(zip(frontiers[depth], retained))
        variable = ORDER[depth]
        states, masks = Counter(), Counter()
        for value in DOMAINS[variable]:
            fields[variable] = value
            leaves = [
                tables[name][tuple(fields[field] for field in SCOPES[name])]["verdict"]
                for name in complete[depth]
            ]
            next_verdict = aggregate([verdict, *leaves])
            child_states, child_masks = walk(
                depth + 1, tuple(fields[field] for field in frontiers[depth + 1]), next_verdict
            )
            states.update(child_states)
            multiplicity = 3 if variable == "producer" and value == "on" else 1
            masks.update({answer: count * multiplicity for answer, count in child_masks.items()})
        return states, masks

    states, masks = walk(0, (), "pass")
    masks["conflict"] = STATE_COUNT - sum(masks.values())
    return {
        "source_outcomes": dict(states),
        "mask_outcomes": dict(masks),
        "order": ORDER,
        "frontiers": frontiers,
        "max_frontier": max(map(len, frontiers)),
        "cache_states": walk.cache_info().currsize,
        "cache_hits": walk.cache_info().hits,
    }


def exhaustive(trial, tables):
    rows = []
    omissions = {name: Counter() for name in ("consumer", "repair")}
    for raw in range(STATE_COUNT):
        view = trial.view(raw)
        fields = normalized(raw)
        require(bool(view.conflicts) == (fields is None), f"structural mismatch at mask {raw}")
        if view.conflicts:
            verdicts = {}
            outcome = "conflict"
        else:
            require(fields == view.facts, f"source projection mismatch at mask {raw}")
            verdicts = trial.checks(raw)
            predicted = projected_checks(tables, fields)
            require(verdicts == predicted, f"factor mismatch at mask {raw}: {verdicts} vs {predicted}")
            outcome = aggregate(verdicts.values())
            # A smaller declared scope uses the omitted variable's base
            # value for its representative. The exhaustive oracle stays fixed.
            for omitted, mismatches in omissions.items():
                assumed = projected_checks(tables, fields | {omitted: "off"})
                projected = predicted | {"wire_compatibility": assumed["wire_compatibility"]}
                if projected != verdicts:
                    mismatches["wrong_factor"] += 1
                assumed_outcome = aggregate(projected.values())
                if assumed_outcome != outcome:
                    mismatches[f"{outcome}_as_{assumed_outcome}"] += 1
        rows.append({
            "mask": raw, "selected": selected(raw), "verdicts": verdicts, "outcome": outcome,
            "fingerprint": view.fingerprint, **asdict(view),
        })
    return rows, {name: dict(counter) for name, counter in omissions.items()}


def bounded_experiment(fixture, oracle_rows):
    # Cross-check what the current generic Vepo sampler sees at a fixed budget.
    revisions = [fixture.ids[name] for name in AXES]
    result = fixture.vepo(
        "experiment", "--budget", str(BOUNDED_BUDGET), "--jobs", "2",
        *revisions, "--", "python3", "checks.py",
    )
    observed = json.loads(result.stdout)
    counts = Counter()
    receipts = []
    for row in observed["rows"]:
        raw, check = row["mask"], row["check"]
        expected = oracle_rows[raw]
        verdicts = {}
        if expected["outcome"] == "conflict":
            require(check["reason"] == "composition conflict", f"missing bounded conflict at {raw}")
        else:
            verdicts = read_receipt(check.get("stdout", ""))
            require(verdicts == expected["verdicts"], f"bounded run differs at mask {raw}")
        status = expected["outcome"]
        runner = status if status in ("pass", "fail") else "inconclusive"
        require(check["outcome"] == runner, f"unexpected runner verdict at mask {raw}")
        counts[status] += 1
        receipts.append({
            "mask": raw, "candidate_id": row["candidate_id"], "check_outcome": check["outcome"],
            "outcome": expected["outcome"], "verdicts": verdicts,
        })
    sampled = {row["mask"] for row in receipts}
    require(len(receipts) == len(sampled) == BOUNDED_BUDGET, "bounded run did not spend its subset budget")
    return {
        "budget": BOUNDED_BUDGET,
        "untested_subsets": observed["untested_subsets"],
        "mask_outcomes": dict(counts),
        "wire_failures_seen": sum(row["verdicts"].get("wire_compatibility") == "fail"
                                  for row in receipts),
        "repairs": observed["repairs"],
        "rows": receipts,
    }


def validate_sentinels(rows):
    cases = {
        "base_pass": (mask(), "pass"),
        "three_way_failure": (mask("modern", "producer", "consumer"), "fail"),
        "repair_superset_pass": (mask("modern", "producer", "consumer", "repair"), "pass"),
        "telemetry_unknown": (mask("consumer", "telemetry"), "unknown"),
        "failure_and_unknown": (mask("modern", "producer", "consumer", "telemetry"), "fail"),
        "wire_conflict": (mask("modern", "legacy"), "conflict"),
        "adapter_requires_modern": (mask("adapter"), "fail"),
    }
    for name, (raw, expected) in cases.items():
        require(rows[raw]["outcome"] == expected, f"sentinel {name} did not {expected}")
    require(
        all(row["verdicts"].get("wire_compatibility") != "fail"
            for row in rows if len(row["selected"]) <= 2),
        "a pairwise sample saw the planted higher-order failure",
    )
    mixed = rows[cases["failure_and_unknown"][0]]
    require("unknown" in mixed["verdicts"].values(), "failed candidate lost its unknown")
    return {name: rows[raw] for name, (raw, _) in cases.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vepo", type=Path, required=True, help="path to the Vepo executable")
    parser.add_argument("--output", type=Path, required=True, help="new scratch directory outside the repo")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir()
    fixture = Fixture(args.vepo.resolve(), output)
    projection = Experiment(fixture, "projection")
    tables, structure = factor_tables(projection)
    reductions = eliminate(tables)
    oracle = Experiment(fixture, "oracle")
    rows, negative_control = exhaustive(oracle, tables)
    sentinels = validate_sentinels(rows)
    bounded = bounded_experiment(fixture, rows)
    require(
        Counter(row["outcome"] for row in rows) == reductions["mask_outcomes"],
        "separator counts differ from exhaustive raw-mask counts",
    )
    clean_states = {row["fingerprint"]: row["outcome"] for row in rows if row["fingerprint"]}
    require(
        Counter(clean_states.values()) == reductions["source_outcomes"],
        "separator counts differ from distinct clean source counts",
    )
    summary = {
        "projection": projection.totals(), "oracle": oracle.totals(),
        "separator": reductions, "omitted_scope": negative_control,
        "bounded_experiment": {key: value for key, value in bounded.items() if key != "rows"},
    }
    evidence = {
        "format_version": 1, "vepo_version": fixture.vepo("--version").stdout.strip(),
        "git_base": fixture.git_base, "axis_delta_ids": fixture.ids, "mask_bits": BITS,
        "factor_tables": {
            name: {
                "scope": SCOPES[name],
                "rows": [{"values": values, **row} for values, row in table.items()],
            }
            for name, table in tables.items()
        },
        "structural_witnesses": structure, "oracle_rows": rows, "sentinels": sentinels,
        "bounded_experiment_rows": bounded["rows"],
        "summary": summary,
    }
    (output / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
