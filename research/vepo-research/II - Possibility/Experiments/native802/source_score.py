"""Score visible edits by a signed objective or by mean disagreement plus a byte price."""

import argparse
import json
from pathlib import Path

from effect_spectrum import Budget
from factored_query import Slice
from factored_spectrum import FactoredSpectrum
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


def custom_weights(doc, mapping, size):
    if (type(doc) is not dict or doc.get("mapping") != mapping
            or type(doc.get("weights")) is not list or len(doc["weights"]) != size
            or any(type(n) is not int for n in doc["weights"])):
        return None
    return doc["weights"]


def run(problem, inventory, args):
    mapping, variables, base, final, callers, chunks, _ = instance(problem, inventory)
    model = decode(read(args.model), mapping, variables)
    out = dict(mapping=mapping, revisions=REFS, discovery=problem.discovery,
               inventory=inventory.parsing, grounding=inventory.discovery)
    if model is None or not valid(model, base):
        return dict(out, status="invalid input")
    weights = None
    if args.weights:
        weights = custom_weights(read(args.weights), mapping, len(chunks))
        if weights is None:
            return dict(out, status="invalid weights")
    data = model, base, final, callers, chunks
    index = FactoredSpectrum(*data, delay=args.delay)
    counts = index.counts
    out.update(total=sum(counts.values()), counts=counts, delay=args.delay, compiler=index.work,
               arithmetic=index.arithmetic)
    if not counts:
        return dict(out, status="infeasible")
    distance = max(counts, key=counts.get) if args.distance is None else args.distance
    out.update(distance=distance, occurrences=len(chunks))
    if distance not in counts:
        return dict(out, status="empty layer")
    layer = Slice(index, distance)
    n = layer.total
    freq = layer.frequency
    if weights is None:
        # Score in integer units. Break primary ties toward the larger bill.
        scale = 1+sum(b for _, _, b in chunks)
        weights = [(1000000*(n-2*f)+args.price*n*b)*scale-b
                   for f, (_, _, b) in zip(freq, chunks, strict=True)]
        out.update(price_per_million=args.price, secondary="larger labelled bill")
    else:
        out.update(secondary=None)
    work = Budget()
    result = layer.minimize(weights, work)
    changes = result.changes
    bill, old, new, direct = witness(*data, changes, distance)
    mask = {i for i in old if old[i] != new[i]}
    loss = sum(n-f if j in changes else f for j, f in enumerate(freq))
    score = result.cost
    if not args.weights:
        score = 1000000*loss+args.price*n*bill[1]
        require(result.cost+1000000*sum(freq)*scale == score*scale-bill[1])
        out.update(denominator=1000000*n)
    audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, bill)
    audit["status"] = "verified"
    return dict(out, status="optimal", population=n, votes=layer.work, pricing=work,
                disagreement=loss, score=score, ties=result.count, actual=bill,
                xor=sorted(changes), audit=audit, pinned_witness=direct,
                old_changes=sorted(i for i in old if old[i] != model[i]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--price", type=int, default=300, help="byte price in millionths")
    group.add_argument("--weights", type=Path, help="JSON mapping and signed integer occurrence weights")
    parser.add_argument("--distance", type=int, help="exact minimum flips (default first mode)")
    parser.add_argument("--delay", type=int, default=8, help="visible degree penalty from 0 to 16000")
    args = parser.parse_args()
    if args.price < 0:
        parser.error("price must be nonnegative")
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
