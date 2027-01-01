"""Ground a source model while preserving all caller truth values under hard edit budgets."""

import argparse
import json
from pathlib import Path

from attached_inverse import lift, observe
from attached_ordinal import fingerprint
from lift_front import LiftFront, support
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from repair_rules import holds, labels, toggle, valid
from repair_sources import changed
from rust_observations import reader
from source_laws import Grounded
from source_ordinal import digest
from source_space import SourceSpace
from visit_route import REFS


def decode(model, mapping, variables):
    if type(model) is not dict or model.get("mapping") != mapping:
        return None
    values = model.get("active")
    if type(values) is not list or not all(type(i) is int for i in values):
        return None
    selected = set(values)
    if len(values) != len(selected) or not selected <= variables:
        return None
    return {i: i in selected for i in variables}


def instance(problem, inventory):
    a = problem.a
    variables = a.source | a.gates.keys()
    callers = {j: tuple(problem.chunks[j][2:4]) for j in sorted(inventory.older | inventory.newer)}
    rows = list(map(tuple, inventory.clauses))
    split = len(rows)-inventory.discovery["extra"]
    require(0 <= split <= len(rows))
    fixed = rows[:split]+problem.guards
    mapping = digest([problem.mapping, fixed, sorted(set(rows[split:])), sorted(callers.items())])
    chunks = [(path, (r, g), n) for path, _, r, g, n, _ in problem.chunks]
    return mapping, variables, fixed, rows+problem.guards, callers, chunks, rows[split:]


def run(problem, inventory, model, limits, rank):
    mapping, variables, fixed, hard, callers, chunks, extra = instance(problem, inventory)
    x = decode(model, mapping, variables)
    summary = dict(mapping=mapping, revisions=REFS, limits=limits, rank=rank)
    if x is None or not valid(x, fixed):
        return dict(summary, status="invalid input")
    index = LiftFront(x, hard, callers, chunks)
    frontier = [dict(cost=c, count=node.count, weights=support(c, index.plans, index.work))
                for c, node in sorted(index.plans.items())]
    summary.update(frontier=frontier, callers=len(callers), retained=sorted(labels(x, callers)),
                   before=sorted(i for i in x if x[i]), work=index.work,
                   violations=sum(not valid(x, [row]) for row in extra),
                   discovery=problem.discovery, inventory=inventory.parsing,
                   grounding=inventory.discovery)
    cost = index.best(limits)
    if cost is None:
        return dict(summary, status="infeasible")
    count = index.plans[cost].count
    summary.update(cost=cost, count=count)
    if not 0 <= rank < count:
        return dict(summary, status="invalid rank")
    mask = index.mask(cost, rank)
    summary.update(audit_mask(problem, inventory, x, hard, callers, chunks, mask, cost))
    return summary


def audit_mask(problem, inventory, x, hard, callers, chunks, mask, cost):
    """Materialize a selected answer, reparse it and compare the cost to actual paths."""
    a = problem.a
    y = toggle(x, mask)
    require(valid(y, hard) and labels(x, callers) == labels(y, callers))
    full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
    before = observe(a.atlas.paths, a.atlas.materialize(full), Work())
    after, audit = problem.audit(inventory, y)
    paths = changed(before, after)
    delta = [(p, n) for p, pair, n in chunks
             if all(holds(x, t) for t in pair) != all(holds(y, t) for t in pair)]
    require(set(paths) == {p for p, _ in delta})
    require((len(paths), sum(n for _, n in delta), len(mask)) == cost)
    return dict(status="optimal", input_image=fingerprint(before), changed_paths=paths,
                flips=sorted(mask), active=sorted(i for i in y if y[i]), source=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("lift_example.json"),
                        help="input JSON with mapping and active switch IDs")
    parser.add_argument("--max-paths", type=int)
    parser.add_argument("--max-bytes", type=int, help="changed labelled occurrence bytes")
    parser.add_argument("--max-flips", type=int, help="physical switches including gates")
    parser.add_argument("--rank", type=int, default=0, help="zero-based mask rank at the best cost")
    args = parser.parse_args()
    limits = (args.max_paths, args.max_bytes, args.max_flips)
    if any(v is not None and v < 0 for v in limits):
        parser.error("negative budget")
    with args.model.open("rb") as stream:
        data = stream.read(2**20+1)
    if len(data) > 2**20:
        parser.error("input exceeds one MiB")
    model = json.loads(data)
    try:
        old, new = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(old, new, binary)
            result = run(problem, Grounded(problem, binary), model, limits, args.rank)
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
