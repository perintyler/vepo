"""Find or check low-peak orders for importing whole Rust files."""

import argparse
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require, verify
from migration_order import Budget, Scheduler
from pair_synthesis import pins
from route_bounds import direct


def run(refs, old, new, record=None):
    paths = [p for p in sorted(old.keys() | new.keys()) if old.get(p, b"") != new.get(p, b"")]
    stats = Counter()
    ids, graph, local = source_graph(old, new, stats)
    require(stats["file_bits"] == len(paths))
    t = SimpleNamespace(d=Diagram(len(paths)))
    a = direct(t, graph, local, 0)
    b = direct(t, graph, local, (1 << len(paths))-1)
    budget = Budget()
    if record is None:
        plan = Scheduler(paths, a, b, budget).solve()
    else:
        require(record["refs"] == list(refs))
        plan = record["plan"]
    x = verify(paths, a, b, plan, budget.charge)
    observed = direct(t, graph, local, x)
    for r, s, m in zip(a, b, observed, strict=True):
        require(bool(r & x and s & ~x) == bool(m & x and m & ~x))
    stats.update(budget)
    stats.update(roots=len(ids), graph_visits=t.d.visits)
    if record is not None:
        return dict(verified=True, lower=plan["lower"], upper=plan["upper"], work=stats)
    return dict(refs=list(refs), plan=plan, work=stats)


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = pins()
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--all", action="store_true", help="all five pinned pairs")
    selection.add_argument("--pair", choices=sorted(pairs))
    selection.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"), help="trusted full IDs")
    parser.add_argument("--check", type=Path, help="check saved JSON without running search")
    args = parser.parse_args(argv)
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    results = {}
    sources = {}
    try:
        saved = json.loads(args.check.read_bytes()) if args.check else {}
        for tag, refs in pairs.items():
            record = None
            if args.check:
                record = saved[tag]
                require(isinstance(record, dict))
            for ref in refs:
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            results[tag] = run(refs, sources[refs[0]], sources[refs[1]], record)
    except (ValueError, TypeError, KeyError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
