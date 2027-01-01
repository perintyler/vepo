"""Rank exact attached source maps and recover a legal item-level completion."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from attached_inverse import invert, lift, observe, satisfies
from attached_rules import derive
from line_edits import read_snapshot
from migration_check import require
from order_blocks import Work
from ordinal_diagram import address, compile_index, min_fill
from ordinal_rules import simplify
from source_ordinal import Atlas, digest, TREE
from visit_route import REFS


SPLITS = {
    **TREE,
    (900, -1326, -1787, 1884): 2152,
    (-900, 2109): 2152,
    (-900, 2109, -2152): 1654,
    (900, -1326, 1787, 2109): 1654,
    (-900, -2109, 2020): 1654,
    (-900, -2109, 2020, 1654): 1652,
}
VERSION = "attached-v1-positive-first-reverse-false-first"
DIRECTORY = Path(__file__).with_name("attached_sizes.json")


def partition(variables, clauses, work):
    def visit(path):
        if path in SPLITS:
            v = SPLITS[path]
            require(v in variables and v not in map(abs, path))
            for i in (v, -v):
                yield from visit(path + (i,))
            return
        fixed, rows = simplify(clauses, path, work)
        graph = {v: set() for v in variables - set(map(abs, fixed))}
        for c in rows:
            scope = set(map(abs, c))
            work.charge("initial", len(scope)**2)
            for i in scope:
                graph[i].update(scope - {i})
        order, _ = min_fill(graph, work)
        yield path, sorted(fixed), rows, order

    yield from visit(())


def fingerprint(files):
    return digest([(p, sha256(b).hexdigest()) for p, b in sorted(files.items())])


class Attached:
    """One cached interval. Use a separate instance per independent reader."""

    def __init__(self, old, new):
        self.atlas = Atlas(old, new)
        self.work = Work()
        self.build = Work()
        self.source, self.gates, self.clauses, self.rules, self.archive = derive(self.atlas, self.work)
        variables = self.source | self.gates.keys()
        self.leaves = list(partition(variables, self.clauses, self.work))
        self.sizes = tuple(json.loads(DIRECTORY.read_bytes()))
        require(len(self.leaves) == len(self.sizes) == len(SPLITS)+1)
        require(all(type(z) is int and z > 0 for z in self.sizes))
        self.total = sum(self.sizes)
        self.mapping = digest([VERSION, self.atlas.mapping, sorted(self.source),
                               sorted(self.gates.items()), self.clauses, self.rules,
                               self.archive, self.leaves, self.sizes])
        require(self.mapping == "ec074707d5eee58b369095e314d3b57a49756d931afd696593ddf3b095c7a927")
        self.active = self.index = None

    def load(self, j):
        if self.active != j:
            self.active = self.index = None
            _, _, rows, order = self.leaves[j]
            w = Work()
            index = compile_index(set(order), rows, order, w)
            self.build.update({k: w[k] for k in ("apply", "nodes", "index", "remove")})
            self.build["max_live"] = max(self.build["max_live"], w["peak"])
            self.active, self.index = j, index
        require(self.index[0] == self.sizes[j])
        return self.index

    def select(self, k):
        """Return the attached bytes and one complete legal item assignment."""
        require(type(k) is int and 0 <= k < self.total)
        for j, size in enumerate(self.sizes):
            if k < size:
                work = Work()
                model = address(self.load(j), k, work)
                model.update({abs(i): i > 0 for i in self.leaves[j][1]})
                require(all(satisfies(c, model) for c in self.clauses))
                full = lift(self.atlas, {v: model[v] for v in self.source}, self.archive)
                return observe(self.atlas.paths, self.atlas.materialize(full), work), full
            k -= size
        raise ValueError("uncovered ordinal")

    def rank(self, files):
        """Recover the ordinal from the exact attached bytes alone."""
        w = Work()
        x, _ = invert(self.atlas, files, self.source, self.rules, self.archive, w)
        for i, args in self.gates.items():
            x[i] = satisfies(args, x)
        require(all(satisfies(c, x) for c in self.clauses))
        j, = (k for k, (path, _, _, _) in enumerate(self.leaves)
              if all(x[abs(i)] == (i > 0) for i in path))
        require(all(x[abs(i)] == (i > 0) for i in self.leaves[j][1]))
        return sum(self.sizes[:j]) + address(self.load(j), None, w, x)

    def certify(self):
        """Recompute every count and both boundary images per interval."""
        start = 0
        boundaries = []
        for size in self.sizes:
            for k in (start, start+size-1):
                image, full = self.select(k)
                require(self.rank(image) == k)
                boundaries.append((k, fingerprint(image), digest(sorted(full.items()))))
            start += size
        check = digest(boundaries)
        require(check == "0ecf96db10e22d5fc88551ca03310c485323de10828329e3155c2707de6a913f")
        return check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--ordinal", type=int, default=0)
    opts = parser.parse_args()
    old, new = map(read_snapshot, REFS)
    a = Attached(old, new)
    proof = a.certify() if opts.check else None
    image, full = a.select(opts.ordinal)
    require(a.rank(image) == opts.ordinal)
    endpoints = []
    if opts.check:
        for state in (old, new):
            expected = observe(a.atlas.paths, state, Work())
            k = a.rank(expected)
            require(a.select(k)[0] == expected)
            endpoints.append(k)
    print(json.dumps(dict(mapping=a.mapping, total=a.total, boundaries=proof,
                          ordinal=opts.ordinal, image=fingerprint(image), paths=len(image),
                          switches=sum(full.values()), endpoints=endpoints, work=a.work,
                          discovery=a.atlas.work, build=a.build), sort_keys=True))


if __name__ == "__main__":
    main()
