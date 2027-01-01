"""Navigate the minimum dictionaries for saved whole-file products."""

import argparse
from collections import Counter
import json
from pathlib import Path

import dictionaries
from dictionaries import source_graph
from guarded_reach import digit
from line_edits import read_snapshot
from route_bounds import verify_maximum
from trace_index import Router


def build(tag, spec, old, new):
    stats = Counter()
    ids, graph, masks = source_graph(old, new, stats)
    forms = {digit(int(j)): v for j, v in spec["rows"].items()}
    t = Router(stats["file_bits"], ids, graph, masks, forms, tag == "021")
    assert t.size == spec["expected"]
    stats.update(t.stats)
    t.stats = stats
    return t, graph, masks


def verify(tag, spec, old, new, witness):
    t, graph, masks = build(tag, spec, old, new)
    x, maximum = witness
    t.stats.update(verify_maximum(t, graph, masks, x, maximum))
    t.stats.update(roots=len(t.ids), nodes=len(t.d.nodes), apply=len(t.d.ops),
                   edge_visits=t.d.visits, moments=t.d.states, plans=len(t.plans))
    return dict(minimum=t.size, maximum=maximum, witness=hex(x), work=t.stats)


def query(t, args):
    if args.source is not None:
        if args.root is None:
            counts = Counter(t.route(name, args.source) for name in t.ids)
            return [dict(address=k, anchor=hex(t.anchor(k)), roots=count)
                    for k, count in sorted(counts.items())]
        name = args.root.encode()
        if name not in t.ids:
            raise ValueError("unknown root spelling")
        k = t.route(name, args.source)
    elif args.address is not None:
        k = args.address
    else:
        k = t.address(args.member)
    return dict(address=k, anchor=hex(t.anchor(k)))


def main(argv=None):
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    specs = json.loads(Path(dictionaries.__file__).with_suffix(".json").read_bytes())
    witnesses = json.loads(Path(__file__).with_name("routing_witnesses.json").read_bytes())
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pair", nargs="?", choices=sorted(specs))
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify-all", action="store_true", help="verify all five worst cases")
    mode.add_argument("--paths", action="store_true", help="show the numbered file choices")
    mode.add_argument("--source", type=lambda s: int(s, 0), help="route a file mask")
    mode.add_argument("--address", type=int, help="decode a zero-based dictionary address")
    mode.add_argument("--member", type=lambda s: int(s, 0), help="invert a dictionary member")
    p.add_argument("--root", help="limit --source to one spelling")
    args = p.parse_args(argv)
    if bool(args.pair) == args.verify_all:
        p.error("choose a pair for queries and omit the pair for --verify-all")
    if args.root is not None and args.source is None:
        p.error("--root requires --source")
    sources = {}
    results = {}
    for tag in ([args.pair] if args.pair else specs):
        spec = specs[tag]
        for ref in (spec["old"], spec["new"]):
            if ref not in sources:
                sources[ref] = read_snapshot(ref)
        old, new = sources[spec["old"]], sources[spec["new"]]
        if args.verify_all:
            results[tag] = verify(tag, spec, old, new, witnesses[tag])
        elif args.paths:
            paths = [f for f in sorted(old.keys() | new.keys())
                     if old.get(f, b"") != new.get(f, b"")]
            results = dict(enumerate(paths, 1))
        else:
            t, _, _ = build(tag, spec, old, new)
            try:
                results = query(t, args)
            except (ValueError, IndexError) as error:
                p.error(str(error))
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
