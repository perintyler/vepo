"""Verify a visible repair policy, then materialize an ideal source repair."""

import argparse
import json
from pathlib import Path

from image_certificate import certify
from image_front import ImageFront
from image_policy import ImagePolicy
from line_edits import read_snapshot
from migration_check import require
from repair_rules import labels, toggle, valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_policy import read
from source_space import SourceSpace
from visit_route import REFS


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    example = Path(__file__).with_name("lift_example.json")
    anchor = decode(read(example), mapping, variables)
    doc = read(Path(__file__).with_name("image_proof.json"))
    require(anchor is not None and mapping == doc["mapping"])
    policy = ImagePolicy(anchor, base, final, callers, chunks, doc)
    result = dict(mapping=mapping, revisions=REFS, proof=certify(policy, doc),
                  support=len(policy.support), clauses=len(policy.guard),
                  discovery=problem.discovery, inventory=inventory.parsing,
                  grounding=inventory.discovery)
    model = anchor if args.model is None else decode(read(args.model), mapping, variables)
    if model is None or not valid(model, base):
        return dict(result, status="invalid input")

    old = policy.witness(model)
    result.update(match=old is not None)
    if old is None or args.compare:
        index = ImageFront(model, base, final, callers, chunks)
        direct = index.effects()
        require((set(direct) == policy.effects) == (old is not None))
        require(({d for c, d in direct} == {d for c, d in policy.effects}) == (old is not None))
        result.update(direct_work=index.work)
    if old is not None:
        answers = {(c, d): (old, toggle(old, mask)) for c, d, mask in policy.records}
    else:
        answers = direct
    order = sorted(answers, key=lambda key: (key[0], sorted(key[1])))
    result.update(frontier=[dict(cost=c, xor=sorted(d)) for c, d in order])
    if not order:
        return dict(result, status="infeasible")
    if not 0 <= args.choice < len(order):
        return dict(result, status="invalid choice")
    selected = range(len(order)) if args.audit_all and old is not None else [args.choice]
    audits = []
    for i in selected:
        cost, delta = order[i]
        x, y = answers[cost, delta]
        active = labels(model, policy.obs)
        require(active == labels(x, policy.obs) and active ^ delta == labels(y, policy.obs))
        mask = {k for k in x if x[k] != y[k]}
        audit = audit_mask(problem, inventory, x, final, callers, chunks, mask, cost)
        audit.update(choice=i, old_changes=sorted(k for k in x if x[k] != model[k]))
        audits.append(audit)
    return dict(result, status="optimal", audits=audits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, help="source_lift model, default pinned example")
    parser.add_argument("--compare", action="store_true", help="also solve matching images directly")
    parser.add_argument("--choice", type=int, default=0, help="zero-based efficient image rank")
    parser.add_argument("--audit-all", action="store_true", help="audit all three on a match")
    args = parser.parse_args()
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
