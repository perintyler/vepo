"""Select a nearest or next-distance source image and verify the physical repair."""

import argparse
import json
from pathlib import Path

from distance_layers import DistanceLayers
from effect_prices import witness
from line_edits import read_snapshot
from migration_check import require
from nearest_index import Nearest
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
    if args.extra_flip:
        index = DistanceLayers(model, base, final, callers, chunks)
        count = index.counts[1]
        distance = None if index.minimum is None else index.minimum+1
        out.update(minimum=index.minimum, nearest_count=index.counts[0], extra_flip=True)
        layer = (1,)
    else:
        index = Nearest(model, base, final, callers, chunks)
        count, distance = index.count, index.distance
        layer = ()
    out.update(count=count, distance=distance, compiler=index.work)
    if distance is None:
        return dict(out, status="infeasible")
    if not count:
        return dict(out, status="empty layer")
    rank = count-1 if args.last else args.rank
    if not 0 <= rank < count:
        return dict(out, status="invalid rank")
    work = Work()
    delta, old, new = index.select(*layer, rank, work, args.prefer_true)
    require(index.rank(*layer, delta, work) == rank)
    mask = {i for i in old if old[i] != new[i]}
    bill = len({chunks[j][0] for j in delta}), sum(chunks[j][2] for j in delta), len(mask)
    if args.compare:
        actual, _, _, direct = witness(model, base, final, callers, chunks, delta, distance)
        require(actual == bill)
        out.update(pinned_witness=direct)
    audit = audit_mask(problem, inventory, old, final, callers, chunks, mask, bill)
    if args.extra_flip:
        audit["status"] = "verified"
    status = "selected" if args.extra_flip else "optimal"
    return dict(out, status=status, rank=rank, xor=sorted(delta), actual=bill,
                old_changes=sorted(i for i in old if old[i] != model[i]),
                prefer_true=args.prefer_true, recovery=work, audit=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path(__file__).with_name("effect_example.json"))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--rank", type=int, default=0, help="zero-based index within the selected layer")
    group.add_argument("--last", action="store_true", help="select the last image in the layer")
    parser.add_argument("--extra-flip", action="store_true",
                        help="only outputs whose minimum distance is one above the optimum")
    parser.add_argument("--prefer-true", action="store_true", help="prefer high hidden branches")
    parser.add_argument("--compare", action="store_true", help="verify the bill by a pinned solve")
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
