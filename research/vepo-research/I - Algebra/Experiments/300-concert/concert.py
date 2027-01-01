"""Compile, check and jointly run abstract snapshot transactions in three batches."""
import argparse
import json
import sys
from pathlib import Path

from batches import Batches, Schedule
from bulk import Bulk
from git_replay import Index
from grove import combined3
from guards import Leaf, _valid, prefixes
from lifting import recover
from pooled import pareto, project


def _need(ok, message):
    if not ok:
        raise ValueError(message)


def _array(xs, n=None):
    _need(type(xs) is list and (n is None or len(xs) == n), "wrong array shape")
    return xs


def _bytes(x):
    _need(type(x) is str and x, "expected nonempty hex")
    data = bytes.fromhex(x)
    _need(data.hex() == x, "noncanonical hex")
    return data


def _leaf(value):
    if value is None:
        return None
    mode, oid = _array(value, 2)
    _need(type(mode) is int and mode in (0o100644, 0o100755, 0o120000, 0o160000),
          "unknown mode")
    return Leaf(mode, _bytes(oid))


def _program(edges):
    scripts = {}
    for edge in _array(edges):
        u, v, edits = _array(edge, 3)
        _need(type(u) is type(v) is int and -1 <= u < v, "invalid edge")
        _need((u, v) not in scripts, "duplicate edge")
        scripts[u, v] = [(_bytes(p), _leaf(old), _leaf(new))
                         for p, old, new in (_array(x, 3) for x in _array(edits))]
    sinks = {v for _, v in scripts} - {u for u, _ in scripts}
    _need(len(sinks) <= 1, "multiple sinks")
    plan = Bulk.compile(scripts)
    support = frozenset(p for row in scripts.values() for p, _, _ in row)
    return support, dict(plan._updates)


def _index(host):
    files = {}
    for item in _array(host):
        key, x = _array(item, 2)
        p, leaf = _bytes(key), _leaf(x)
        _valid(p)
        _need(p not in files and leaf is not None, "duplicate or missing leaf")
        files[p] = leaf
    index = Index()
    for p, leaf in files.items():
        _need(not any(a in files for a in prefixes(p)), "host is not prefix-free")
        index.change(p, leaf)
    index.work.clear()
    return index


def _checked(names, catalog):
    support, rows = _array(catalog, 2)
    _need(support == sorted(x.hex() for x in names), "catalog support mismatch")
    plans = {}
    for item in _array(rows):
        price, first, second = _array(item, 3)
        p = tuple(_array(price, 4))
        _need(all(type(x) is int and x >= 0 for x in p) and p not in plans,
              "invalid or duplicate price")
        s = Schedule(tuple(map(_bytes, _array(first))), tuple(map(_bytes, _array(second))))
        Batches(names, s, p)
        plans[p] = s
    _need(tuple(sorted(plans)) == combined3(names), "incomplete profile frontier")
    return plans


class _Transaction(Bulk):
    def __init__(self, names, outputs, schedule, point):
        super().__init__(names, outputs)
        self.checker = Batches(names, schedule, point)

    def valid(self, index, *, adaptive=True):
        ok, self.trace = self.checker.validate(index)
        return ok


class Concert:
    """Independent tasks occupy disjoint top-level namespaces."""
    def __init__(self, programs, catalog=None):
        _array(programs)
        if catalog is not None:
            _array(catalog, len(programs))
        self.names, self.outputs, self.tables = set(), {}, []
        reserved = set()
        for i, edges in enumerate(programs):
            names, updates = _program(edges)
            roots = {p.split(b'/', 1)[0] for p in names}
            _need(roots.isdisjoint(reserved), "tasks share a top-level path")
            reserved.update(roots)
            self.names.update(names)
            self.outputs.update(updates)
            plans = recover(names) if catalog is None else _checked(names, catalog[i])
            self.tables.append((names, plans))
        self.front = {(0, 0, 0, 0): ()}
        for _, plans in self.tables:
            candidates = {}
            for p, choices in self.front.items():
                for q in sorted(plans):
                    joint = tuple(a+b for a, b in zip(p, q))
                    candidates.setdefault(joint, choices+(q,))
            self.front = {p: candidates[p] for p in pareto(candidates)}

    def catalog(self):
        return [[sorted(x.hex() for x in names),
                 [[list(p), sorted(k.hex() for k in plans[p].first),
                   sorted(k.hex() for k in plans[p].second)] for p in sorted(plans)]]
                for names, plans in self.tables]

    def run(self, host, budget=None):
        if budget is None:
            budget = min(map(max, self.front))
        _need(type(budget) is int and budget >= 0, "bad worst budget")
        feasible = [p for p in self.front if max(p) <= budget]
        _need(feasible, "infeasible worst budget")
        point = min(feasible, key=lambda p: (p[-1], max(p), p))
        schedule = Schedule((), ())
        for (_, plans), q in zip(self.tables, self.front[point], strict=True):
            schedule += plans[q]
        tx = _Transaction(self.names, self.outputs, schedule, point)
        index = _index(host)
        ok = tx.execute(index)
        _need(sum(tx.trace) <= max(point), "probe bound violated")
        tree = [[p.hex(), [v.mode, v.oid.hex()]] for p, v in sorted(index.files.items())] if ok else None
        return dict(front=project(self.front), point=point, choices=self.front[point],
                    probes=tx.trace, work=dict(index.work), accepted=ok, tree=tree)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("programs", type=Path)
    parser.add_argument("--check", type=Path, help="verify this catalog instead of lifting")
    parser.add_argument("--host", type=Path, help="run and report instead of emitting the catalog")
    parser.add_argument("--budget", type=int, help="worst probes allowed, requires --host")
    args = parser.parse_args()
    if args.budget is not None and args.host is None:
        parser.error("--budget requires --host")
    try:
        cat = None
        if args.check is not None:
            cat = _array(json.loads(args.check.read_bytes()))
        plan = Concert(json.loads(args.programs.read_bytes()), cat)
        value = (plan.catalog() if args.host is None
                 else plan.run(json.loads(args.host.read_bytes()), args.budget))
        print(json.dumps(value, sort_keys=True, separators=(',', ':')))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"concert rejected input: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
