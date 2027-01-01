"""Optimize the total number of missed spelling lookups at the minimum peak."""

import argparse
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require
from migration_order import Budget, Scheduler
from order_total import solve
from pair_synthesis import pins
from route_bounds import direct


def run(refs, old, new, record, checking):
    paths = [p for p in sorted(old.keys() | new.keys()) if old.get(p, b"") != new.get(p, b"")]
    stats = Counter()
    ids, graph, local = source_graph(old, new, stats)
    require(stats["file_bits"] == len(paths))
    t = SimpleNamespace(d=Diagram(len(paths)))
    a = direct(t, graph, local, 0)
    b = direct(t, graph, local, (1 << len(paths))-1)
    budget = Budget()
    if record is None:
        require(not checking)
        peak = Scheduler(paths, a, b, budget).solve()
    else:
        require(record["refs"] == list(refs))
        peak = record["plan"]
    blocks = None
    if checking:
        blocks = record["blocks"]
        require(isinstance(blocks, list) and type(record["total"]) is int)
    result = solve(paths, a, b, peak, blocks)
    plan = result["plan"]
    if checking:
        require(result["total"] == record["total"])
        result = dict(verified=True, total=result["total"], peak=plan["upper"],
                      work=result["work"], peak_work=result["peak_work"])
    index = {p: 1 << i for i, p in enumerate(paths)}
    step = plan["misses"].index(plan["upper"])
    x = sum(index[p] for p in plan["order"][:step])
    observed = direct(t, graph, local, x)
    for m, u, v in zip(observed, a, b, strict=True):
        require(bool(m & x and m & ~x) == bool(u & x and v & ~x))
    stats.update(roots=len(ids), graph_visits=t.d.visits)
    result.update(refs=list(refs), observer=stats, construction=budget)
    return result


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = pins()
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--pair", choices=sorted(pairs))
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plans", type=Path, help="start with verified peak plans")
    mode.add_argument("--check", type=Path, help="verify cumulative plans without discovery")
    args = parser.parse_args(argv)
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    sources, output = {}, {}
    try:
        path = args.check or args.plans
        saved = json.loads(path.read_bytes()) if path else None
        if path and not isinstance(saved, dict):
            raise ValueError("expected plans keyed by pair")
        for name, refs in pairs.items():
            record = None
            if saved is not None:
                record = saved[name]
                require(isinstance(record, dict))
            for ref in refs:
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            output[name] = run(refs, sources[refs[0]], sources[refs[1]], record, bool(args.check))
    except (ValueError, TypeError, KeyError, IndexError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
