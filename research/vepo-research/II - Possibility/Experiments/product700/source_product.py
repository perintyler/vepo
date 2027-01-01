"""Select a distinct repair frontier by prices or labelled edits and audit one result."""

import argparse
import json
from pathlib import Path

from image_front import ImageFront
from image_policy import ImagePolicy
from line_edits import read_snapshot
from migration_check import require
from price_atlas import PriceAtlas
from repair_product import RepairProduct
from repair_rules import labels, toggle, valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_policy import read
from source_space import SourceSpace
from visit_route import REFS


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    anchor = decode(read(Path(__file__).with_name("lift_example.json")), mapping, variables)
    doc = read(Path(__file__).with_name("image_proof.json"))
    require(anchor is not None and doc["mapping"] == mapping)
    policy = ImagePolicy(anchor, base, final, callers, chunks, doc)
    atlas = RepairProduct(policy, doc, read(Path(__file__).with_name("repair_product.json")))
    prices = PriceAtlas(atlas.items, atlas.local)
    result = dict(mapping=mapping, revisions=REFS, inputs=atlas.inputs,
                  price_sets=prices.count, effect_sets=atlas.count, passive_count=atlas.passive_count,
                  base_work=atlas.base_work, product_work=atlas.work, price_work=prices.work,
                  discovery=problem.discovery, inventory=inventory.parsing, grounding=inventory.discovery)
    key = args.effect_rank
    if key is None:
        rank = prices.count-1 if args.price_rank is None else args.price_rank
        if not 0 <= rank < prices.count:
            return dict(result, status="invalid price rank")
        wanted, key = prices.select(rank)
        require(prices.rank(wanted) == rank)
    if not 0 <= key < atlas.count:
        return dict(result, status="invalid effect rank")
    _, group = atlas.fields(key)
    result.update(effect_rank=key, aliases=len(group))
    if not 0 <= args.alias < len(group) or not 0 <= args.passive < atlas.passive_count:
        return dict(result, status="invalid representative")
    x = atlas.source(key, args.alias, args.passive)
    require(valid(x, base))
    answers = atlas.select(key, args.alias)
    require(atlas.rank(answers) == key)
    costs = {c for c, d in answers}
    if args.effect_rank is None:
        require(costs == wanted)
    order = sorted(answers, key=lambda pair: (pair[0], sorted(pair[1])))
    result.update(price_rank=prices.rank(costs), alias=args.alias, passive=args.passive,
                  frontier=[dict(cost=c, xor=sorted(d)) for c, d in order],
                  input_model=dict(mapping=mapping, active=sorted(i for i in x if x[i])))
    if args.compare:
        index = ImageFront(x, base, final, callers, chunks)
        require(index.effects().keys() == answers.keys())
        result.update(direct_work=index.work)
    choice = len(order)-1 if args.choice is None else args.choice
    if not 0 <= choice < len(order):
        return dict(result, status="invalid choice")
    cost, delta = order[choice]
    mask = answers[cost, delta]
    require(labels(toggle(x, mask), policy.obs) == labels(x, policy.obs) ^ delta)
    return dict(result, status="optimal", choice=choice,
                audit=audit_mask(problem, inventory, x, final, callers, chunks, mask, cost))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--price-rank", type=int, help="distinct sets of prices, default last")
    group.add_argument("--effect-rank", type=int, help="distinct priced sets of labelled edits")
    parser.add_argument("--alias", type=int, default=0, help="local representative for the effect set")
    parser.add_argument("--passive", type=int, default=0, help="bit mask of preserved coordinates")
    parser.add_argument("--choice", type=int, help="zero-based choice for audit, default last")
    parser.add_argument("--compare", action="store_true", help="check against the direct paired solver")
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
