"""Verify minimum anchor counts for whole-file mixtures of saved Vepo revisions."""

from collections import Counter
import json
from pathlib import Path

from dictionary_proof import certify
from guarded_reach import Diagram, guarded_graph, union
from line_edits import read_snapshot
from trace_model import observe


def source_graph(old, new, stats, on_call=None):
    files = {p: list(dict.fromkeys((old.get(p, b""), new.get(p, b""))))
             for p in sorted(old.keys() | new.keys())}
    variables = [p for p, choices in files.items() if len(choices) == 2]
    nonempty = {p: [v for v in choices if v] for p, choices in files.items() if any(choices)}
    stats.update(paths=len(files), file_bits=len(variables),
                 parsed=sum(map(len, nonempty.values())))
    if on_call is None:
        ids, rows = observe(nonempty, stats)
    else:
        ids, rows = observe(nonempty, stats, on_call)
    for table in rows.values():
        for p, values in table.items():
            lookup = dict(zip(nonempty[p], values, strict=True))
            lookup[b""] = ((), 0)
            table[p] = [lookup[v] for v in files[p]]
    return guarded_graph(ids, rows, variables)


def verify(tag, spec, old, new):
    stats = Counter()
    ids, graph, masks = source_graph(old, new, stats)
    stats["roots"] = len(ids)
    stats["joint_bits"] = union(masks).bit_count()
    d = Diagram(stats["file_bits"])
    forms = {1 << (int(j)-1): v for j, v in spec["rows"].items()}
    main, extra = certify(d, ids, graph, masks, forms, tag == "021", stats)
    assert main + extra == spec["expected"]
    stats.update(nodes=len(d.nodes), apply=len(d.ops), edge_visits=d.visits,
                 moments=d.states)
    return dict(main=main, extra=extra, minimum=main+extra, work=stats)


def main():
    if not __debug__:
        raise RuntimeError("certificate verification needs assertions")
    specs = json.loads(Path(__file__).with_suffix(".json").read_bytes())
    sources = {}
    results = {}
    for tag, spec in specs.items():
        for ref in (spec["old"], spec["new"]):
            if ref not in sources:
                sources[ref] = read_snapshot(ref)
        results[tag] = verify(tag, spec, sources[spec["old"]], sources[spec["new"]])
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
