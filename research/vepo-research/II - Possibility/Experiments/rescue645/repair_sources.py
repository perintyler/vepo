"""Compile exact caller-preserving syntax repairs for the pinned Rust snapshots."""

import argparse
import json

from caller_additions import Additions
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from repair_relation import Repairs
from repair_rules import excess_event, labels, valid
from rust_observations import reader
from source_laws import Grounded
from source_ordinal import digest
from source_space import SourceSpace
from visit_route import REFS


def changed(first, second):
    return sorted(p for p in first.keys() | second.keys() if first.get(p) != second.get(p))


def describe(model):
    return sorted(i for i in model if model[i])


def compile_problem(problem, inventory):
    variables = problem.a.source | problem.a.gates.keys()
    observed = {j: tuple(problem.chunks[j][2:4]) for j in sorted(inventory.older | inventory.newer)}
    return Repairs(variables, inventory.clauses, problem.guards, observed)


def run(problem, inventory, supplied=None):
    engine = compile_problem(problem, inventory)
    obs = engine.observations
    mapping = digest([problem.mapping, engine.rows, engine.guards, sorted(obs.items())])
    summary = dict(mapping=mapping, revisions=REFS, variables=len(engine.variables),
                   clauses=len(engine.rows), callers=len(obs), program=engine.program,
                   discovery=problem.discovery, inventory=inventory.parsing,
                   grounding=inventory.discovery, proof=engine.proof, relation=engine.work)
    augmented = None
    if supplied is None:
        work = Work()
        event = excess_event(engine.rows, obs, engine.program, work)
        additions = Additions(engine.variables, engine.rows, event, obs)
        x, candidate = additions.example()
        require(valid(x, event))
        augmented = engine.fallback(candidate)
        before, after = labels(x, obs), labels(augmented, obs)
        require(before.isdisjoint(additions.bundle) and before | additions.bundle <= after)
        summary["universal"] = dict(unavailable=len(additions.unavailable),
                                    maximal=additions.maximal, ties=additions.ties,
                                    bundle=sorted(additions.bundle), event=work,
                                    old_projection=additions.original.work,
                                    event_projection=additions.restricted.work,
                                    optimization=additions.work)
    else:
        require(type(supplied) is dict and supplied.get("mapping") == mapping)
        active = supplied.get("active")
        require(type(active) is list and all(type(i) is int for i in active))
        selected = set(active)
        require(len(active) == len(selected) and selected <= engine.variables)
        x = {i: i in selected for i in engine.variables}

    choices = engine.nearest(x)
    repaired = engine.check(x, choices[0])
    baseline = engine.fallback(x)
    source, audit = problem.audit(inventory, x, not valid(x, engine.guards))
    summary.update(status="optimal", active=describe(x), choices=[sorted(s) for s in choices],
                   fallback=sorted(i for i in x if x[i] != baseline[i]),
                   source=dict(audit, retained=sorted(labels(x, obs))))
    if supplied is None:
        require(len(summary["fallback"]) == len(choices[0])+1)
    for key, state in (("nearest", repaired), ("augmented", augmented)):
        if state is not None:
            files, audit = problem.audit(inventory, state)
            summary[key] = dict(audit, active=describe(state), retained=sorted(labels(state, obs)),
                                changed_paths=changed(source, files),
                                removed=sorted(source.keys()-files.keys()),
                                added=sorted(files.keys()-source.keys()))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="JSON with mapping and active fields from a previous run")
    args = parser.parse_args()
    model = None
    if args.model:
        with open(args.model, "rb") as stream:
            data = stream.read(2**20+1)
        if len(data) > 2**20:
            parser.error("model exceeds one MiB")
        model = json.loads(data)
        if not isinstance(model, dict):
            parser.error("expected a model object")
    try:
        old, new = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(old, new, binary)
            result = run(problem, Grounded(problem, binary), model)
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
