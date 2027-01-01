"""Synthesize a batch or answer named syntax queries on a pinned Rust triple."""

import argparse
from base64 import b64encode
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from struct import pack

from line_edits import read_snapshot
from packet_codec import Book, Codec, Reader
from packet_costs import Budget, bill, both_starts, difference
from products import bits
from trace_model import observe


def parse(files, stats):
    """Interpret edges in exactly the declaration universe of these projections."""
    inputs = {p: list(dict.fromkeys(f[p] for f in files if f.get(p)))
              for p in sorted(set().union(*files)) if any(f.get(p) for f in files)}
    calls = set()

    def collect(path, raw, name):
        if path.startswith("crates/vepo-cli/") and raw == files[-1].get(path):
            calls.add(name)

    ids, records = observe(inputs, stats, collect)
    labels = {j: name for name, j in ids.items()}
    tables = [{} for _ in files]
    for j, rows in records.items():
        for path, options in rows.items():
            lookup = dict(zip(inputs[path], options, strict=True))
            for table, projection in zip(tables, files, strict=True):
                raw = projection.get(path)
                if raw and (bag := lookup[raw][0]):
                    edges = tuple(labels[b] for b in bits(lookup[raw][1]))
                    table[labels[j], path] = bag, edges
    return tables, sorted(calls & {z for z, p in tables[-1]})


def rows(table):
    index = defaultdict(dict)
    for (z, p), value in table.items():
        index[z][p] = value
    return index


def trace(index, queries, work):
    pending = list(queries)
    reached = {}
    while pending:
        name = pending.pop()
        if name in reached:
            continue
        reached[name] = index.get(name, {})
        for _, calls in reached[name].values():
            work.charge("visits", 1 + len(calls))
            pending.extend(calls)
    return reached


def supports(index, queries, work):
    """Propagate sets of roots together, adding only previously unseen labels."""
    seen = Counter({q: 1 << i for i, q in enumerate(queries)})
    pending = set(queries)
    while pending:
        q = min(pending)
        pending.remove(q)
        for _, calls in index.get(q, {}).values():
            work.charge("propagate", 1 + len(calls))
            for name in calls:
                if seen[q] & ~seen[name]:
                    seen[name] |= seen[q]
                    pending.add(name)
    return seen


def compile_packets(files, stats):
    tables, queries = parse(files, stats)
    if not 0 < len(queries) <= 1024:
        raise ValueError("expected 1 to 1024 CLI query roots")
    target = tables[-1]
    local_names = {z for table in tables[:2] for z, p in table}
    predicted = [{k: (bag, tuple(z for z in edges if z in local_names))
                  for k, (bag, edges) in table.items()} for table in tables[:2]]
    paths = files[0].keys() | files[1].keys()
    codec = Codec(predicted, paths)
    book = Book(m for f in files[:2] for p, raw in f.items()
                if p.startswith("crates/vepo-cli/")
                for m in re.findall(rb"\b([a-zA-Z_]\w*)\s*\(", raw))
    extra = [(len(book.encode(q)) - 2, 1 << i)
             for i, q in enumerate(queries) if q not in book.ids]
    index = rows(target)
    users = supports(index, queries, stats)
    data, charges = [], []
    for start, table in enumerate(predicted):
        groups = defaultdict(list)
        for key in sorted(table.keys() | target.keys()):
            if table.get(key) != target.get(key) and users[key[0]]:
                groups[users[key[0]]].append(key)
        packets = {h: codec.encode(start, keys, target, stats) for h, keys in groups.items()}
        data.append(packets)
        charges.append(extra + [(len(msg), h) for h, msg in packets.items()])

    # The actual decoder has no target. Parse its donors again in isolation.
    local, _ = parse(files[:2], Counter())
    if local != predicted:
        raise ValueError("receiver baseline mismatch")
    receiver = Codec(local, paths)
    return queries, charges, data, book, index, receiver


def price(charges, mask):
    return [64 + 2 * mask.bit_count() + bill(terms, mask) for terms in charges]


def serve(compiled, refs, mask, work, records=False):
    queries, charges, data, book, target, receiver = compiled
    names = [queries[b.bit_length() - 1] for b in bits(mask)]
    request = b"Q" + b"".join(bytes.fromhex(r) for r in refs)
    request += pack(">H", len(names)) + b"".join(map(book.encode, names))
    reader = Reader(request)
    if reader.read(1) != b"Q" or [reader.read(20).hex() for _ in refs] != refs:
        raise ValueError("reference header mismatch")
    decoded = [book.get(reader) for _ in range(reader.number(2))]
    if reader or decoded != names:
        raise ValueError("request failed to round trip")
    costs = price(charges, mask)
    start = costs.index(min(costs))
    response = bytes([start]) + b"".join(msg for h, msg in data[start].items() if h & mask)
    observed = trace(rows(receiver.receive(response)), decoded, work)
    if observed != trace(target, names, work) or len(request) + len(response) != costs[start]:
        raise ValueError("incorrect answer or byte count")
    result = dict(names=[z.decode() for z in names], prices=costs, start=start,
                  reached=len(observed), request=len(request), reply=len(response))
    if records:
        result["records"] = {
            z.decode(): {path: dict(bodies=[b64encode(b).decode() for b in bag],
                                   calls=[c.decode() for c in calls])
                         for path, (bag, calls) in record.items()}
            for z, record in observed.items()
        }
    return result

def plan(compiled, refs, work, *, rank=None, names=None, limit=None,
         all_ranks=False, records=False):
    queries, charges = compiled[:2]
    n = len(queries)
    result = dict(refs=refs, roots=n, packets=list(map(len, compiled[2])))
    if names is not None:
        ids = {q.decode(): 1 << i for i, q in enumerate(queries)}
        if len(set(names)) != len(names) or not set(names) <= ids.keys():
            raise ValueError("unknown or repeated spelling")
        selection = sum(ids[z] for z in names)
    else:
        best, budgets = both_starts(n, *charges)
        curve = [(64 + 2*k + v, c, m) for k, (v, c, m) in enumerate(best)]
        if limit is not None:
            if limit < 64:
                raise ValueError("budget below minimum transaction size")
            rank = max(i for i, row in enumerate(curve) if row[0] <= limit)
        if rank is None:
            rank = n // 2
        if not 0 <= rank <= n:
            raise ValueError("invalid batch size")
        value, count, selection = curve[rank]
        result.update(rank=rank, minimum=value, distinct=count, optimization=budgets)
        if all_ranks:
            result["curve"] = [row[:2] for row in curve]
        signed = Budget()
        low, high = difference(*charges, signed)
        for v, mask in (low, high):
            a, b = price(charges, mask)
            if a-b != v:
                raise ValueError("invalid regret witness")
        result.update(worst_fixed=[high[0], -low[0]], comparison=signed)
    result["answer"] = serve(compiled, refs, selection, work, records)
    return result


def main(argv=None):
    if not __debug__:
        raise RuntimeError("parser checks require assertions")
    triples = json.loads(Path(__file__).with_name("query_triples.json").read_bytes())
    parser = argparse.ArgumentParser(description=__doc__)
    case = parser.add_mutually_exclusive_group(required=True)
    case.add_argument("--triple", choices=triples)
    case.add_argument("--all", action="store_true")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--rank", type=int)
    choice.add_argument("--budget", type=int)
    choice.add_argument("--names", nargs="+")
    choice.add_argument("--catalog", action="store_true")
    parser.add_argument("--curve", action="store_true")
    parser.add_argument("--records", action="store_true", help="include exact local answer")
    args = parser.parse_args(argv)
    if args.records and args.catalog:
        parser.error("--records requires a query or synthesized batch")
    if args.curve and (args.names or args.catalog):
        parser.error("--curve requires optimization")
    results = {}
    for case_id in triples if args.all else [args.triple]:
        refs = triples[case_id]
        files = [read_snapshot(r) for r in refs]
        stats = Budget()
        if args.catalog:
            _, queries = parse(files, stats)
            results[case_id] = [x.decode() for x in queries]
            continue
        model = compile_packets(files, stats)
        results[case_id] = plan(model, refs, stats, rank=args.rank, names=args.names,
                                limit=args.budget, all_ranks=args.curve,
                                records=args.records)
        results[case_id]["producer_and_check"] = stats
    print(json.dumps(results, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
