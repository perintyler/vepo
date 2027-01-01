"""Search efficient occurrence and labelled-byte tradeoffs at a fixed minimum distance."""

import argparse
import json
from pathlib import Path

from effect_spectrum import Budget
from edit_frontier import frontier, supported
from factored_spectrum import FactoredProof
from effect_prices import witness
from line_edits import read_snapshot
from migration_check import require
from repair_rules import valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_policy import read
from source_space import SourceSpace
from visit_route import REFS


def choose(rows, maximum):
    """Minimize edits then bytes by default, or bytes then edits within a cap."""
    if maximum is None:
        return rows[0] if rows else None
    require(type(maximum) is int and maximum >= 0)
    return next((r for r in reversed(rows) if r.edits <= maximum), None)


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    model = decode(read(args.model), mapping, variables)
    out = dict(mapping=mapping, revisions=REFS, discovery=problem.discovery,
               inventory=inventory.parsing, grounding=inventory.discovery)
    if model is None or not valid(model, base):
        return dict(out, status="invalid input")
    data = model, base, final, callers, chunks
    index = FactoredProof(*data, delay=args.delay)
    out.update(distance=args.distance, max_edits=args.max_edits, delay=args.delay,
               compiler=index.work, factoring=index.arithmetic, occurrences=index.size)
    if index.root is None:
        return dict(out, status="infeasible")
    work = Budget()
    rows = frontier(index, args.distance, [b for _, _, b in chunks], work)
    chain = supported(rows)
    out.update(search=work, frontier=[
        dict(edits=r.edits, labelled_bytes=r.bill, ties=r.count, supported=i in chain)
        for i, r in enumerate(rows)])
    if not rows:
        return dict(out, status="empty layer")
    selected = choose(rows, args.max_edits)
    if selected is None:
        return dict(out, status="edit cap infeasible")
    changes = selected.changes
    bill, old, new, direct = witness(*data, changes, args.distance)
    mask = {i for i in old if old[i] != new[i]}
    require((len(changes), bill[1], bill[2]) == (selected.edits, selected.bill, args.distance))
    audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, bill)
    audit["status"] = "verified"
    return dict(out, status="optimal", edits=selected.edits, ties=selected.count,
                actual=bill, xor=sorted(changes), audit=audit, pinned_witness=direct,
                old_changes=sorted(i for i in old if old[i] != model[i]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    parser.add_argument("--distance", type=int, required=True, help="exact minimum physical flips")
    parser.add_argument("--max-edits", type=int, help="minimize labelled bytes within this edit limit")
    parser.add_argument("--delay", type=int, default=8, help="visible degree penalty from 0 to 16000")
    args = parser.parse_args()
    if args.distance < 0 or args.max_edits is not None and args.max_edits < 0:
        parser.error("distance and edit limit must be nonnegative")
    if not 0 <= args.delay <= 16000:
        parser.error("delay outside 0 to 16000")
    try:
        before, after = map(read_snapshot, REFS)
        with reader() as binary:
            problem = SourceSpace(before, after, binary)
            result = run(problem, Grounded(problem, binary), args)
    except OverflowError as exc:
        result = dict(status="unknown", limit=str(exc))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
