"""Address byte-distinct lexical source maps from two pinned Vepo revisions."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from item_family import relation, segments
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from ordinal_diagram import address, compile_index, min_fill
from ordinal_rules import collide, parity_nullity, reduce_clauses, simplify
from visit_proof import components, implications
from visit_route import REFS


# Performance hints only. Every split is visited at both polarities.
TREE = {
    (): 900,
    (900,): 1326,
    (-900,): 2109,
    (900, -1326): 1787,
    (900, -1326, -1787): 1884,
    (-900, -2109): 2020,
    (900, 1326): 1787,
    (900, -1326, 1787): 2109,
    (900, -1326, -1787, -1884): 2152,
    (900, -1326, -1787, -1884, -2152): 2109,
}
DIRECTORY = Path(__file__).with_name("ordinal_sizes.json")
VERSION = "item-map-v1-positive-first-then-reverse-false-first"


def digest(obj):
    return sha256(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def quotient(variables, clauses, work):
    graph = implications(variables, clauses, work)
    rep = {i: min(row) for row in components(graph, work) for i in row}
    reduced = set()
    for c in clauses:
        row = {rep[i] if i > 0 else -rep[-i] for i in c}
        if not any(-i in row for i in row):
            reduced.add(tuple(sorted(row)))
    return rep, reduce_clauses(set(rep.values()), sorted(reduced), work)


def partition(variables, clauses, work):
    """Leave free variables in the domain even when every occurrence vanishes."""
    seen = set()

    def visit(path):
        fixed, residual = simplify(clauses, path, work)
        if path in TREE:
            seen.add(path)
            v = TREE[path]
            require(v > 0 and any(v in c or -v in c for c in residual))
            yield from visit(path + (v,))
            yield from visit(path + (-v,))
            return
        graph = {v: set() for v in variables - set(map(abs, fixed))}
        for c in residual:
            row = set(map(abs, c))
            work.charge("pairs_initial", len(row)**2)
            for v in row:
                graph[v].update(row - {v})
        order, _ = min_fill(graph, work)
        yield path, fixed, residual, order

    yield from visit(())
    require(seen == TREE.keys())


def injective(streams, n, work):
    ids = sorted(abs(g) for stream in streams for g, _ in stream if g)
    require(ids == list(range(1, n + 1)))
    for stream in streams:
        if parity_nullity(stream, work):
            require(collide(stream, work) is None)


class Atlas:
    """Load one leaf at a time. Use certify to recompute the entire directory."""

    def __init__(self, old, new, sizes=None):
        self.work = Work()
        self.paths, labels, self.streams = segments(old, new, self.work)
        injective(self.streams, len(labels), self.work)
        self.clauses = relation(old, new, self.paths, self.streams, self.work)
        self.ids = set(range(1, len(labels) + 1))
        self.rep, reduced = quotient(self.ids, self.clauses, self.work)
        self.leaves = list(partition(set(self.rep.values()), reduced, self.work))
        self.active = self.index = None
        self.build = Work()
        self.query = Work()
        self.sizes = None
        if sizes is None:
            sizes = json.loads(DIRECTORY.read_bytes())
        if sizes == "derive":
            sizes = [self.load(j)[0] for j in range(len(self.leaves))]
        require(len(sizes) == len(self.leaves))
        require(all(type(z) is int and z > 0 for z in sizes))
        self.sizes = tuple(sizes)
        self.total = sum(self.sizes)
        manifest = [[(g, sha256(b).hexdigest()) for g, b in stream] for stream in self.streams]
        rules = [(p, sorted(f), r, o) for p, f, r, o in self.leaves]
        self.mapping = digest([VERSION, REFS, self.paths, manifest, self.clauses,
                               sorted(self.rep.items()), rules, self.sizes])

    def load(self, j):
        if self.active != j:
            self.index = self.active = None
            _, _, residual, order = self.leaves[j]
            work = Work()
            result = compile_index(set(order), residual, order, work)
            if self.sizes is not None:
                require(result[0] == self.sizes[j])
            self.build.update({k: work[k] for k in ("apply", "index", "nodes", "remove")})
            self.index, self.active = result, j
        return self.index

    def validate(self, model):
        require(model.keys() == self.ids and all(type(v) is bool for v in model.values()))
        require(all(type(i) is int and model[i] == model[self.rep[i]] for i in self.ids))
        require(all(any(model[abs(i)] == (i > 0) for i in c) for c in self.clauses))

    def select(self, k):
        require(type(k) is int and 0 <= k < self.total)
        for j, size in enumerate(self.sizes):
            if k < size:
                model = address(self.load(j), k, self.query)
                model.update({abs(x): x > 0 for x in self.leaves[j][1]})
                full = {i: model[self.rep[i]] for i in self.ids}
                self.validate(full)
                return full
            k -= size
        raise ValueError("uncovered rank")

    def rank(self, model):
        self.validate(model)
        matches = [j for j, (p, _, _, _) in enumerate(self.leaves)
                   if all(model[abs(x)] == (x > 0) for x in p)]
        require(len(matches) == 1)
        j, = matches
        return sum(self.sizes[:j]) + address(self.load(j), None, self.query, model)

    def materialize(self, model):
        self.validate(model)
        result = {}
        for p, stream in zip(self.paths, self.streams, strict=True):
            buf = b"".join(b for g, b in stream if not g or model[abs(g)] == (g > 0))
            if buf:
                result[p] = buf
        return result

    def certify(self, old, new):
        offset = 0
        for size in self.sizes:
            for k in (offset, offset + size - 1):
                require(self.rank(self.select(k)) == k)
            offset += size
        endpoints = []
        for sign, state in [(False, old), (True, new)]:
            k = self.rank(dict.fromkeys(self.ids, sign))
            require(self.materialize(self.select(k)) == state)
            endpoints.append(k)
        return endpoints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="recount every interval")
    parser.add_argument("--ordinal", type=int, default=0)
    opts = parser.parse_args()
    old, new = (read_snapshot(ref) for ref in REFS)
    atlas = Atlas(old, new)
    endpoints = atlas.certify(old, new) if opts.check else None
    model = atlas.select(opts.ordinal)
    require(atlas.rank(model) == opts.ordinal)
    files = atlas.materialize(model)
    print(json.dumps(dict(mapping=atlas.mapping, total=atlas.total, endpoints=endpoints,
                          ordinal=opts.ordinal, selected=[i for i in sorted(model) if model[i]],
                          files=len(files), size=sum(map(len, files.values())),
                          image=digest([(p, sha256(b).hexdigest()) for p, b in sorted(files.items())]),
                          discovery=atlas.work, build=atlas.build, query=atlas.query), sort_keys=True))


if __name__ == "__main__":
    main()
