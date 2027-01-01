"""Certify a minimum-peak, minimum-total file migration from two revisions."""

import argparse
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from dictionaries import source_graph
from guarded_reach import Diagram
from line_edits import read_snapshot
from migration_check import require
from order_portfolio import check, optimize
from route_bounds import direct


def run(refs, old, new, saved=None):
    paths = [p for p in sorted(old.keys() | new.keys()) if old.get(p, b"") != new.get(p, b"")]
    stats = Counter()
    ids, graph, local = source_graph(old, new, stats)
    require(len(paths) == stats["file_bits"])
    family = SimpleNamespace(d=Diagram(len(paths)))
    a = direct(family, graph, local, 0)
    b = direct(family, graph, local, (1 << len(paths))-1)
    if saved is None:
        result = optimize(paths, a, b)
        plan = result["incumbent"] if result["status"] == "unresolved" else result["plan"]
    else:
        require(isinstance(saved, dict) and saved["refs"] == list(refs))
        result = check(paths, a, b, saved)
        plan = saved["plan"]
    step = plan["misses"].index(plan["upper"])
    index = {p: 1 << i for i, p in enumerate(paths)}
    mask = sum(index[p] for p in plan["order"][:step])
    observed = direct(family, graph, local, mask)
    for support, u, v in zip(observed, a, b, strict=True):
        require(bool(support & mask and support & ~mask) == bool(u & mask and v & ~mask))
    stats.update(roots=len(ids), graph_visits=family.d.visits)
    result.update(refs=list(refs), observer=stats)
    return result


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    pairs = json.loads(Path(__file__).with_name("order_pairs.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true")
    choice.add_argument("--pair", choices=sorted(pairs))
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"))
    parser.add_argument("--check", type=Path, help="verify certified records for selected pairs")
    args = parser.parse_args(argv)
    if args.pair:
        pairs = {args.pair: pairs[args.pair]}
    if args.refs:
        pairs = {"custom": args.refs}
    sources, output = {}, {}
    try:
        records = json.loads(args.check.read_bytes()) if args.check else None
        if args.check:
            require(isinstance(records, dict))
        for name, refs in pairs.items():
            saved = None
            if args.check:
                saved = records[name]
                require(isinstance(saved, dict))
            for ref in refs:
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            output[name] = run(refs, sources[refs[0]], sources[refs[1]], saved)
    except (KeyError, IndexError, TypeError, ValueError, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
