"""Synthesize and address expected minimum byte-disagreement observations."""

import argparse
from hashlib import sha256
from itertools import product
import json

from attached_inverse import invert, lift, observe, satisfies
from attached_ordinal import Attached, fingerprint
from attached_rules import TRUE
from line_edits import read_snapshot
from migration_check import require
from occurrence_counts import frequencies
from order_blocks import Work
from ordinal_diagram import address
from preference_cores import certify, discover, soft
from source_ordinal import digest
from visit_route import REFS, targets


MAPPING = "ec074707d5eee58b369095e314d3b57a49756d931afd696593ddf3b095c7a927"
PATH = "crates/vepo-project/src/reconcile.rs"
IDS = (2005, 2006, 2007, 2008)
CUT = (-2006, 2005)


def variants(a):
    """Bind the measured local check to all sixteen exact projections."""
    require(a.mapping == MAPPING)
    streams = dict(zip(a.atlas.paths, a.atlas.streams, strict=True))
    parent = "crates/vepo-project/src/lib.rs"
    root = streams[parent]
    require(any(not g and any(PATH in choices for choices in targets(parent, b))
                for g, b in root))
    stream = streams[PATH]
    rep = a.atlas.rep
    require({rep[abs(g)] for g, _ in stream if g} == set(IDS))
    files = []
    for bits in product([False, True], repeat=len(IDS)):
        x = dict(zip(IDS, bits))
        buf = b"".join(b for g, b in stream if not g or x[rep[abs(g)]] == (g > 0))
        files.append((buf, satisfies(CUT, x)))
    hashes = [sha256(buf).hexdigest() for buf, _ in files]
    require(digest(hashes) == "94b6f2d4b2ce3d46a52e42cc2dad1763dcfd52232cd9e5c909a9bb5d2be36976")
    require([i for i, (_, ok) in enumerate(files) if not ok] == [4, 5, 6, 7])
    return files


class Medians:
    """Single-reader index over minimizers, measured cut on candidates by default."""

    def __init__(self, a, local=True):
        require(a.mapping == MAPPING and type(local) is bool)
        self.a = a
        self.clauses = a.clauses.copy()
        if local:
            variants(a)
            self.clauses.append(CUT)
        self.chunks, self.inference = frequencies(a)
        votes = a.total
        self.work = Work()
        base = sum(b * min(v, votes-v) for _, _, _, _, b, v in self.chunks)
        strict = [row for row in self.chunks if 2*row[-1] != votes]
        weights = [b * abs(votes-2*v) for _, _, _, _, b, v in strict]
        prefs = [soft(r, g, 2*v > votes) for _, _, r, g, _, v in strict]
        self.groups = discover(self.clauses, prefs, list(range(len(prefs))), self.work)
        result = certify(self.clauses, prefs, weights, self.groups, a.source | a.gates.keys(), self.work)
        if result is None:
            raise ValueError("disjoint conflict bound did not certify these medians")
        self.index, self.fixed, self.lost = result
        self.loss = base + sum(weights[j] for j in self.lost)
        self.count = self.index[0]
        self.mapping = digest(["median-v1", a.mapping, local, digest(self.chunks),
                               sorted(self.fixed.items()), [v for v, _ in self.index[1]]])

    def validate(self, x):
        require(all(satisfies(c, x) for c in self.clauses))
        model = x | {TRUE: True}
        loss = 0
        for _, _, r, g, b, v in self.chunks:
            present = all(model[abs(i)] == (i > 0) for i in (r, g))
            loss += b * (self.a.total - v if present else v)
        require(loss == self.loss)

    def select(self, k):
        x = self.fixed | address(self.index, k, Work())
        self.validate(x)
        a = self.a
        full = lift(a.atlas, {i: x[i] for i in a.source}, a.archive)
        return observe(a.atlas.paths, a.atlas.materialize(full), Work()), full

    def rank(self, files):
        a = self.a
        w = Work()
        x, _ = invert(a.atlas, files, a.source, a.rules, a.archive, w)
        for i, args in a.gates.items():
            x[i] = satisfies(args, x)
        self.validate(x)
        require(all(x[i] == v for i, v in self.fixed.items()))
        return address(self.index, None, w, x)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int, default=0)
    parser.add_argument("--without-local-cut", action="store_true")
    parser.add_argument("--verify-formatter", action="store_true")
    args = parser.parse_args()
    a = Attached(*map(read_snapshot, REFS))
    index = Medians(a, not args.without_local_cut)
    files, model = index.select(args.ordinal)
    require(index.rank(files) == args.ordinal)
    global_rank = a.rank(files)
    require(a.select(global_rank) == (files, model))
    for k in {0, index.count - 1, 10**12}:
        require(index.rank(index.select(k)[0]) == k)
    checks = None
    if args.verify_formatter:
        from median_format import check
        checks = check(variants(a), PATH, files)
    print(json.dumps(dict(mapping=index.mapping, optimal=index.count, population=a.total,
                          total_loss=index.loss, mean=index.loss/a.total, conflicts=index.groups,
                          losses=index.lost, inference=index.inference, search=index.work,
                          ordinal=args.ordinal, attached_ordinal=global_rank, image=fingerprint(files),
                          paths=len(files), size=sum(map(len, files.values())), formatter=checks),
                     sort_keys=True))


if __name__ == "__main__":
    main()
