"""Schedule the finest atomic file groups consistent with the lexical index."""

import argparse
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from atomic_groups import Groups
from atomic_moves import insertion
from atomic_total import certify
from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from order_portfolio import optimize, check
from route_bounds import direct


def schedule(groups, a, b, up, down):
    # A certified unrestricted optimum can be sorted without adding a miss.
    result = optimize(groups.ids, up, down)
    if result["status"] == "certified":
        return result
    work = Work()
    order, misses = insertion(groups, a, b, work)
    plan = dict(order=order, misses=misses, upper=max(misses), lower=0,
                core=0, pairs={})
    try:
        proof = certify(groups, up, down, plan)
    except OverflowError as error:
        result["attempts"].append(str(error))
        proof = None
    prior = dict(construction=result["construction"], work=result["work"],
                 attempts=result["attempts"], insertion=work)
    if proof is not None:
        return dict(proof, prior=prior)
    return dict(status="unresolved", lower=result["lower"], upper=plan["upper"],
                incumbent=plan, prior=prior)


def replay(groups, up, down, record):
    require(record["status"] == "certified" and isinstance(record["blocks"], list))
    if record["method"] != "activation":
        return check(groups.ids, up, down, record)
    verified = certify(groups, up, down, record["plan"], record["blocks"])
    require(type(record["total"]) is int and verified["total"] == record["total"])
    return dict(verified=True, peak=verified["plan"]["upper"], total=verified["total"],
                work=verified["work"], peak_work=verified["peak_work"])


def run(refs, old, new, saved=None):
    groups = Groups.compile(old, new)
    stats = Counter()
    ids, graph, local = source_graph(old, new, stats)
    require(stats["file_bits"] == len(groups.paths))
    family = SimpleNamespace(d=Diagram(len(groups.paths)))
    old_masks = direct(family, graph, local, 0)
    new_masks = direct(family, graph, local, (1 << len(groups.paths))-1)
    a, b, up, down = groups.lift(old_masks, new_masks)
    if saved is None:
        result = schedule(groups, a, b, up, down)
        plan = result.get("plan") or result["incumbent"]
    else:
        require(isinstance(saved, dict) and saved["refs"] == list(refs))
        result = replay(groups, up, down, saved)
        plan = saved["plan"]
    order = groups.repair(plan["order"])
    batches = groups.realize(order, old_masks, new_masks, plan["misses"])
    if saved is None:
        result["batches"] = batches
    else:
        require(saved["batches"] == batches)
    rank = plan["misses"].index(plan["upper"])
    x = sum(groups.units[j] for j in order[:rank])
    concrete = direct(family, graph, local, x)
    for m, u, v in zip(concrete, old_masks, new_masks, strict=True):
        require(bool(m & x and m & ~x) == bool(u & x and v & ~x))
    stats.update(roots=len(ids), graph_visits=family.d.visits, groups=len(order),
                 clauses=len(groups.clauses), implications=len(groups.rules))
    return dict(result, refs=list(refs), observer=stats)


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--pair", choices=sorted(pairs))
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"))
    parser.add_argument("--check", type=Path, help="verify a saved certified order")
    args = parser.parse_args(argv)
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    sources, output = {}, {}
    try:
        records = json.loads(args.check.read_bytes()) if args.check else {}
        require(isinstance(records, dict))
        for name, refs in pairs.items():
            saved = records[name] if args.check else None
            if args.check:
                require(isinstance(saved, dict))
            for ref in refs:
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            output[name] = run(refs, sources[refs[0]], sources[refs[1]], saved)
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
