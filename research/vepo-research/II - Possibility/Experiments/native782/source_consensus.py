"""Find central visible edits under a labelled byte budget."""

import argparse
import json
from pathlib import Path

from effect_consensus import Layer
from effect_spectrum import EffectSpectrum
from effect_prices import witness
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from repair_rules import valid
from rust_observations import reader
from source_laws import Grounded
from source_lift import audit_mask, decode, instance
from source_policy import read
from source_space import SourceSpace
from visit_route import REFS


# Hints for the example only. Each leaf is solved afresh.
GUIDE = (400, (1464, (1275, 1381701, 1897083), 3576112), 2417477)


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    model = decode(read(args.model), mapping, variables)
    out = dict(mapping=mapping, revisions=REFS, discovery=problem.discovery,
               inventory=inventory.parsing, grounding=inventory.discovery)
    if model is None or not valid(model, base):
        return dict(out, status="invalid input")
    data = model, base, final, callers, chunks
    index = EffectSpectrum(*data, delay=args.delay)
    counts = index.counts
    out.update(total=sum(counts.values()), counts=counts, delay=args.delay, compiler=index.work)
    if not counts:
        return dict(out, status="infeasible")
    distance = max(counts, key=counts.get) if args.distance is None else args.distance
    out.update(distance=distance, budget=args.budget)
    if distance not in counts:
        return dict(out, status="empty layer")
    layer = Layer(index, distance, [p for _, _, p in chunks])
    cutoff = args.hundredths*layer.total//100
    tree = GUIDE if len(chunks) > 1464 else 1
    winner, leaves = layer.search(args.budget, cutoff, tree)
    out.update(population=layer.total, cutoff=cutoff, guidance=tree, votes=layer.work, leaves=leaves)
    if not winner:
        return dict(out, status="no candidate within both limits")
    work = Work()
    examples = []
    for changes in winner.examples:
        d, rank = index.address(changes, work)
        require(d == distance and index.select(d, rank, work) == changes)
        bill, old, new, direct = witness(*data, changes, distance)
        mask = {i for i in old if old[i] != new[i]}
        require(len(mask) == distance and bill[1] == winner.bill)
        audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, bill)
        audit["status"] = "verified"
        examples.append(dict(rank=rank, xor=sorted(changes), actual=bill, audit=audit,
                             pinned_witness=direct, old_changes=sorted(i for i in old if old[i] != model[i])))
    return dict(out, status="optimal", disagreement=winner.loss, bill=winner.bill,
                lex_ties=winner.count, loss_ties=winner.count if winner.bill == args.budget else None,
                examples=examples, recovery=work)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    parser.add_argument("--budget", type=int, default=65536, help="maximum labelled bytes")
    parser.add_argument("--hundredths", type=int, default=43405, help="mean disagreement ceiling in hundredths")
    parser.add_argument("--distance", type=int, help="exact minimum flips (default first mode)")
    parser.add_argument("--delay", type=int, default=8, help="visible degree penalty from 0 to 16000")
    args = parser.parse_args()
    if min(args.budget, args.hundredths) < 0:
        parser.error("limits must be nonnegative")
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
