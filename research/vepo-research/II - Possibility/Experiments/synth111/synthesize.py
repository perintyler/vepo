"""Synthesize minimum dictionaries using at most two addresses per query."""

import argparse
from collections import Counter
import json
from pathlib import Path

import dictionaries
from dictionaries import source_graph
from line_edits import read_snapshot
from pair_index import PairIndex
from route_bounds import direct


def verify(t, graph, masks, x):
    """Check every root at one source by independent concrete propagation."""
    addresses = t.addresses(x)
    anchors = [t.anchor(k) for k in addresses]
    actual = direct(t, graph, masks, x)
    for name, i in t.ids.items():
        side = t.side(name, x)
        assert side == bool(actual[i] & (anchors[0] ^ x))
        assert not actual[i] & (anchors[side] ^ x)
    return anchors


def query(t, x, root):
    addresses = t.addresses(x)
    if root is None:
        counts = Counter(t.side(name, x) for name in t.ids)
    else:
        if root not in t.ids:
            raise ValueError("unknown root spelling")
        counts = {t.side(root, x): 1}
    return [dict(address=addresses[i], mask=hex(t.anchor(addresses[i])), roots=n)
            for i, n in sorted(counts.items())]


def synthesize(old, new, source=None, root=None):
    stats = Counter()
    ids, graph, masks = source_graph(old, new, stats)
    if b"main" not in ids:
        raise ValueError("the graph needs a main root")
    t = PairIndex(stats["file_bits"], ids, graph, masks, stats)
    result = dict(main_traces=t.lower, joint_traces=t.joint, work=stats)
    if t.plan is None:
        result["status"] = "no plan found"
    else:
        result.update(status="certified", minimum=t.lower,
                      worst=1 if t.lower == t.joint else 2, plan=t.plan.report())
        for x in (0, (1 << t.d.n)-1):
            verify(t, graph, masks, x)
        if source is not None:
            result["routes"] = query(t, source, root)
    stats.update(roots=len(ids), nodes=len(t.d.nodes), apply=len(t.d.ops),
                 edge_visits=t.d.visits, moments=t.d.states,
                 hidden=t.available.bit_count())
    return result


def pins():
    data = json.loads(Path(dictionaries.__file__).with_suffix(".json").read_bytes())
    return {tag: (spec["old"], spec["new"]) for tag, spec in data.items()}


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    refs = pins()
    p = argparse.ArgumentParser(description=__doc__)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true", help="verify all pinned pairs")
    choice.add_argument("--pair", choices=sorted(refs))
    choice.add_argument("--refs", nargs=2, metavar=("OLD", "NEW"), help="two trusted full IDs")
    p.add_argument("--source", type=lambda s: int(s, 0), help="route a whole-file mask")
    p.add_argument("--root", help="limit --source to one spelling")
    args = p.parse_args(argv)
    if args.root is not None and args.source is None:
        p.error("--root requires --source")
    if args.all and args.source is not None:
        p.error("--source requires one pair")
    if args.pair:
        refs = {args.pair: refs[args.pair]}
    if args.refs:
        refs = {"custom": args.refs}
    results, sources = {}, {}
    for tag, (a, b) in refs.items():
        try:
            for ref in (a, b):
                if ref not in sources:
                    sources[ref] = read_snapshot(ref)
            root = args.root.encode() if args.root is not None else None
            results[tag] = synthesize(sources[a], sources[b], args.source, root)
        except (ValueError, OverflowError) as error:
            p.error(str(error))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
