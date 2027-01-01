"""Compile a source repair family and audit a selected visible repair at a chosen price."""

import argparse
import json
from pathlib import Path

from effect_compile import EffectFamily
from effect_prices import EffectPrices, witness
from image_front import ImageFront
from line_edits import read_snapshot
from migration_check import require
from repair_rules import valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_policy import read
from source_space import SourceSpace
from visit_route import REFS


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    model = decode(read(args.model), mapping, variables)
    out = dict(mapping=mapping, revisions=REFS, discovery=problem.discovery,
               inventory=inventory.parsing, grounding=inventory.discovery)
    if model is None or not valid(model, base):
        return dict(out, status="invalid input")
    weights = [1 if args.unit else n for _, _, n in chunks]
    if args.weights:
        doc = read(args.weights)
        if (type(doc) is not dict or doc.get("mapping") != mapping
                or type(doc.get("weights")) is not list or len(doc["weights"]) != len(chunks)
                or any(type(n) is not int or n <= 0 for n in doc["weights"])):
            return dict(out, status="invalid weights")
        weights = doc["weights"]
    if not set(args.prepaid) <= {p for p, _, _ in chunks}:
        return dict(out, status="invalid prepaid path")

    family = EffectFamily(model, base, final, callers, chunks)
    prices = EffectPrices(family, chunks, weights, args.prepaid)
    order = sorted(prices.counts)
    out.update(possible=family.count, live=len(prices.live)-2, compiler=family.work,
               diagram=family.diagram.work, pricing=prices.work, prepaid=sorted(set(args.prepaid)),
               weighting="custom" if args.weights else "unit" if args.unit else "bytes",
               frontier=[dict(cost=c, count=prices.counts[c]) for c in order])
    if args.compare:
        charged = [(p, q, n) for (p, q, _), n in zip(chunks, weights, strict=True)]
        direct = ImageFront(model, base, final, callers, charged)
        require(direct.plans.keys() == prices.counts.keys())
        # The direct solver counts plan traces, which can coincide on a visible effect.
        require(all(direct.plans[c].count >= n for c, n in prices.counts.items()))
        traces = sum(node.count for node in direct.plans.values())
        if traces <= 512:
            require(sum(prices.counts.values()) <= traces)
            require(direct.effects().keys() == {
                (c, prices.select(c, j)) for c, n in prices.counts.items() for j in range(n)
            })
        out.update(direct=direct.work, traces=traces, compared_effects=traces <= 512)
    if not order:
        return dict(out, status="infeasible")
    if not 0 <= args.price < len(order):
        return dict(out, status="invalid price")
    cost = order[args.price]
    if not 0 <= args.rank < prices.counts[cost]:
        return dict(out, status="invalid rank")

    changes = prices.select(cost, args.rank)
    require(prices.rank(cost, changes) == args.rank)
    index, physical = family.diagram.rank(family.root, changes)
    require(physical == cost[2] and family.diagram.select(family.root, index) == (changes, physical))
    actual, old, new, work = witness(model, base, final, callers, chunks, changes, physical)
    mask = {i for i in old if old[i] != new[i]}
    audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, actual)
    require(cost == (len(set(audit["changed_paths"])-set(args.prepaid)),
                     sum(weights[i] for i in changes), len(mask)))
    return dict(out, status="optimal", cost=cost, rank=args.rank, possible_rank=index,
                xor=sorted(changes), actual=actual, witness=work, audit=audit,
                old_changes=sorted(i for i in old if old[i] != model[i]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--unit", action="store_true", help="charge one per changed occurrence")
    group.add_argument("--weights", type=Path, help="JSON mapping ID and positive occurrence weights")
    parser.add_argument("--prepaid", action="append", default=[], help="waive this file fee")
    parser.add_argument("--price", type=int, default=0, help="index in the sorted frontier")
    parser.add_argument("--rank", type=int, default=0, help="index within this price")
    parser.add_argument("--compare", action="store_true", help="also solve the numeric problem")
    args = parser.parse_args()
    if args.compare and args.prepaid:
        parser.error("direct comparison requires undiscounted file fees")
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
