"""Address a balanced Rust image on a shortest route with minimum peak batch size."""

import argparse
import json

from attached_inverse import observe
from effect_spectrum import Budget
from line_edits import read_snapshot
from migration_check import require
from nearest_reduce import Infeasible
from repair_rules import labels, valid
from route_address import select
from route_audit import audit
from route_branch import BranchSpectrum
from route_components import Route, endpoints
from route_image import SymbolicRoute
from route_packets import compact
from route_saturation import SaturatedRoute, minimum_total_bound
from route_suffix import select_derivation
from rust_observations import reader
from source_bridge import DEFAULTS, donor
from source_laws import Grounded
from source_lift import instance
from source_space import SourceSpace


def prepare(problem, inventory, strategy):
    """Derive donor constraints and the optimal route relation."""
    require(strategy in ("table", "symbolic", "saturate"))
    symbolic = strategy == "symbolic"
    saturate = strategy == "saturate"
    code, variables, base, hard, callers, chunks, _ = instance(problem, inventory)
    work = Budget()
    images = [observe(problem.a.atlas.paths, src, work) for src in (problem.old, problem.new)]
    inputs = [donor(problem, image, work) for image in images]
    require(all(x.keys() == variables and valid(x, base) for x in inputs))
    obs = {j: q for j, (_, q, _) in enumerate(chunks)}
    left, right = [labels(x, obs) for x in inputs]
    start, end, peak = endpoints(variables, hard, obs, left, right, work)
    distance = sum(start[i] != end[i] for i in variables)
    if saturate:
        peak = minimum_total_bound(start, end, hard, peak, work)
        route = SaturatedRoute(start, end, hard, peak, work)
    else:
        route = (SymbolicRoute if symbolic else Route)(start, end, hard, peak, work)
    out = dict(mapping=code, discovery=problem.discovery, grounding=inventory.discovery,
               parsing=inventory.parsing, work=work, peak=peak, distance=distance,
               exclusions=sorted(route.cuts), variables=len(variables), observations=len(obs),
               covered=left | right == obs.keys(), start=sorted(i for i in start if start[i]),
               end=sorted(i for i in end if end[i]))
    return route, chunks, images, callers, out


def finish(problem, inventory, route, images, callers, out, middle, pack):
    """Expand and audit just the selected route."""
    work, peak = out["work"], out["peak"]
    if middle is None:
        return dict(out, status="empty_band")
    steps, split = route.expand(middle, work)
    if pack:
        steps, split, out["packing"] = compact(route, middle, steps, split, work)
    require(max(map(len, steps), default=0) == peak)
    out.update(steps=steps, split=split, selected=sorted(i for i in middle if middle[i]))
    out["audit"] = audit(problem, inventory, images, route, middle, steps, split, callers)
    return dict(out, status="optimal")


def run(problem, inventory, rank=None, strategy="table"):
    route, chunks, images, callers, out = prepare(problem, inventory, strategy)
    distance = out["distance"]
    args = route.start, route.end, route.rows, chunks, distance//2, (distance+1)//2, rank, out
    if strategy == "saturate":
        out["objective"] = "minimum total flips, then minimum peak"
        middle = select_derivation(*args)
    else:
        middle = select(*args, BranchSpectrum if strategy == "symbolic" else None)
    return finish(problem, inventory, route, images, callers, out, middle, strategy != "table")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revisions", nargs=2, default=DEFAULTS, metavar=("OLDER", "NEWER"))
    parser.add_argument("--rank", type=int, help="zero-based rank in strategy order, default volume // 2")
    parser.add_argument("--strategy", choices=("table", "symbolic", "saturate"), default="table",
                        help="saturate uses derivation order. Others use chunk index order.")
    args = parser.parse_args()
    if args.rank is not None and args.rank < 0:
        parser.error("rank must be nonnegative")
    try:
        before, after = map(read_snapshot, args.revisions)
        with reader() as binary:
            problem = SourceSpace(before, after, binary)
            out = run(problem, Grounded(problem, binary), args.rank, args.strategy)
    except (OverflowError, Infeasible) as exc:
        out = dict(status="unknown", reason=str(exc))
    print(json.dumps(dict(out, revisions=args.revisions), sort_keys=True))


if __name__ == "__main__":
    main()
