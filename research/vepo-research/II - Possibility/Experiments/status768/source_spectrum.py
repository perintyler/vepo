"""Count source images at every minimum distance and verify a chosen edit set."""

import argparse
import json
from pathlib import Path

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
    mode = max(counts, key=counts.get)
    distance = mode if args.distance is None else args.distance
    count = counts.get(distance, 0)
    out.update(minimum=min(counts), maximum=max(counts), mode=mode, distance=distance, count=count)
    if not count:
        return dict(out, status="empty layer")
    rank = count-1 if args.last else args.rank
    if not 0 <= rank < count:
        return dict(out, status="invalid rank")
    work = Work()
    delta = index.select(distance, rank, work)
    require(index.address(delta, work) == (distance, rank))
    bill, old, new, direct = witness(*data, delta, distance)
    mask = {i for i in old if old[i] != new[i]}
    require(len(mask) == distance)
    audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, bill)
    # The pinned solve proves the distance of this output only.
    audit["status"] = "verified"
    return dict(out, status="selected", rank=rank, xor=sorted(delta), actual=bill,
                old_changes=sorted(i for i in old if old[i] != model[i]),
                recovery=work, pinned_witness=direct, audit=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--rank", type=int, default=0, help="zero-based index within the selected layer")
    group.add_argument("--last", action="store_true", help="select the last image in the layer")
    parser.add_argument("--distance", type=int, help="exact minimum flips (default first mode)")
    parser.add_argument("--delay", type=int, default=2, help="visible degree penalty from 0 to 16000")
    args = parser.parse_args()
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
