"""Prepare legal whole-file bases for exact spelling traces of a third revision."""

import argparse
import json
from collections import Counter
from itertools import combinations

from atomic_groups import Groups, union
from line_edits import read_snapshot
from order_blocks import Work
from products import bits
from trace_model import observe


def candidates(groups, terms, work):
    """Terms are (old rejection mask, new rejection mask, bytes, group bit)."""
    positive = union(y for a, b, c, y in terms if c and a & ~b)
    negative = union(y for a, b, c, y in terms if c and b & ~a)
    neighborhoods = {y: (y | groups.pred[y]) & negative for y in bits(positive)}
    unions = {0}
    for row in sorted(set(neighborhoods.values())):
        work.charge("unions", len(unions))
        unions.update([z | row for z in unions])
        if len(unions) > 2048:
            raise OverflowError("too many distinct negative neighborhoods")
    result = []
    for z in sorted(unions):
        work.charge("expand", len(neighborhoods))
        x = union(y | groups.pred[y] for y, row in neighborhoods.items() if not row & ~z)
        if x & negative != z:
            raise ArithmeticError("inconsistent conflict graph")
        result.append(x)
    return result


def dominates(x, y, terms, work):
    """Sufficient proof that x never costs more than y, with at most one loss path."""
    work.charge("comparison", len(terms))
    pairs = [(b if x & g else a, b if y & g else a, c)
             for a, b, c, g in terms if c and g & (x ^ y) and a != b]
    losses = [(p & ~q, q, c) for p, q, c in pairs if p & ~q]
    if not losses:
        return True
    if len(losses) > 1:
        return False
    hits, veto, price = losses[0]
    for root in bits(hits):
        work.charge("guaranteed", len(pairs))
        # Every batch incurring this loss hits root for at least one such
        # root and avoids veto. Count only gains immune to all other roots.
        if sum(c for p, q, c in pairs if q & root and not p & ~veto) < price:
            return False
    return True


def bill(terms, mask, x):
    return sum(c for a, b, c, g in terms if mask & (b if x & g else a))


def prepare(groups, terms, n, work):
    bases = candidates(groups, terms, work)
    deleted = []
    if len(bases) <= 32:
        for y in list(bases):
            for x in bases:
                if y != x and dominates(x, y, terms, work):
                    deleted.append((y, x))
                    bases.remove(y)
                    break
    # A batch with a unique winning candidate forces a distinct menu slot.
    # Missing certificates weaken only the lower bound.
    witnesses = {}
    if len(bases) == 1:
        return bases, deleted, witnesses
    changed = union(x ^ bases[0] for x in bases)
    active = [r for r in terms if r[2] and r[3] & changed and r[0] != r[1]]
    features = sorted({s for p, q, _, _ in active for s in (p, q) if s})
    reps = {}
    work.charge("features", n * len(features))
    for i in range(n):
        signature = sum(1 << j for j, s in enumerate(features) if s >> i & 1)
        if signature:
            reps.setdefault(signature, 1 << i)
    for size in (1, 2):
        for part in combinations(reps.values(), size):
            if len(witnesses) == len(bases) or work["samples"] == 20_000:
                return bases, deleted, witnesses
            cost = len(bases) * (len(active) + 2)
            if work["score"] + cost > 10_000_000:
                return bases, deleted, witnesses
            work.charge("samples", 1)
            work.charge("score", cost)
            mask = sum(part)
            scores = [bill(active, mask, x) for x in bases]
            best = min(scores)
            if scores.count(best) == 1:
                witnesses.setdefault(bases[scores.index(best)], mask)
    return bases, deleted, witnesses


class Overlay:
    def __init__(self, old, new, target):
        if not __debug__:
            raise RuntimeError("parser checks require assertions")
        self.work = Work()
        self.parser = Counter()
        self.groups = Groups.compile(old, new)
        self.paths = sorted(old.keys() | new.keys() | target.keys())
        arms = {p: [d.get(p, b"") for d in (old, new, target)] for p in self.paths}
        inputs = {p: list(dict.fromkeys(v for v in row if v)) for p, row in arms.items()
                  if any(row)}
        calls = set()

        def record(path, raw, name):
            if path.startswith("crates/vepo-cli/") and raw == target.get(path):
                calls.add(name)

        if len(self.paths) > 512 or sum(map(len, inputs.values())) > 318:
            raise OverflowError("projection too large")
        ids, self.rows = observe(inputs, self.parser, record) if inputs else ({}, {})
        for table in self.rows.values():
            for path, options in table.items():
                lookup = dict(zip(inputs[path], options, strict=True))
                lookup[b""] = ((), 0)
                table[path] = [lookup[v] for v in arms[path]]
        self.roots = {name.decode(): ids[name] for name in sorted(calls & ids.keys())
                      if any(row[2][0] for row in self.rows[ids[name]].values())}
        if len(self.roots) > 4096:
            raise OverflowError("root limit")
        self.reached = dict.fromkeys(self.rows, 0)
        for i, b in enumerate(self.roots.values()):
            self.reached[b] = 1 << i
        todo = set(self.roots.values())
        while todo:
            b = todo.pop()
            for _, _, (_, edges) in self.rows[b].values():
                self.work.charge("propagate", 1 + edges.bit_count())
                for j in bits(edges):
                    if self.reached[b] & ~self.reached[j]:
                        self.reached[j] |= self.reached[b]
                        todo.add(j)

        reject = {p: [0, 0] for p in self.paths}
        for b, table in self.rows.items():
            for path, options in table.items():
                for i in (0, 1):
                    if options[i] != options[2]:
                        reject[path][i] |= self.reached[b]
        units = {self.groups.paths[b.bit_length() - 1]: 1 << i
                 for i, unit in enumerate(self.groups.units) for b in bits(unit)}
        self.terms = [(a, b, len(arms[p][2]), units.get(p, 0))
                      for p, (a, b) in reject.items()]
        if any(a != b and not y for a, b, _, y in self.terms):
            raise ArithmeticError("different answers at unchanged path")
        self.bases, self.deleted, self.witnesses = prepare(
            self.groups, self.terms, len(self.roots), self.work)
        for x in self.bases:
            self.check_base(x)

    def check_base(self, x):
        if x < 0 or x & ~self.groups.universe:
            raise ValueError("unknown group")
        files = union(self.groups.units[b.bit_length() - 1] for b in bits(x))
        self.work.charge("clauses", len(self.groups.clauses))
        for clause in self.groups.clauses:
            if not any(bool(files >> (abs(i) - 1) & 1) == (i > 0) for i in clause):
                raise ValueError("illegal base")
        return files

    def verify(self, mask, arms):
        todo = union(b for i, b in enumerate(self.roots.values()) if mask >> i & 1)
        seen = 0
        while todo:
            b = todo & -todo
            seen |= b
            todo ^= b
            for path, options in self.rows[b].items():
                self.work.charge("verify", 1)
                answer = options[arms[path]]
                if answer != options[2]:
                    raise ArithmeticError("wrong path answer")
                todo |= answer[1] & ~seen
        if seen != union(b for b, roots in self.reached.items() if roots & mask):
            raise ArithmeticError("wrong target closure")
        return seen

    def names(self, mask):
        return [name for i, name in enumerate(self.roots) if mask >> i & 1]

    def answer(self, names):
        wanted = set(names)
        if len(wanted) != len(names) or not wanted <= self.roots.keys():
            raise ValueError("unknown or repeated root")
        mask = sum(1 << i for i, name in enumerate(self.roots) if name in wanted)
        self.work.charge("price", len(self.bases) * len(self.terms))
        cost, x = min((bill(self.terms, mask, y), y) for y in self.bases)
        arms = {p: 2 if mask & (b if x & g else a) else int(bool(x & g))
                for p, (a, b, _, g) in zip(self.paths, self.terms, strict=True)}
        seen = self.verify(mask, arms)
        files = self.check_base(x)
        return dict(roots=self.names(mask), base=hex(x), overlay_bytes=cost,
                    newer=[self.groups.paths[b.bit_length() - 1] for b in bits(files)],
                    overlay=[p for p in self.paths if arms[p] == 2],
                    reached=seen.bit_count())

    def summary(self):
        lower = max(1, len(self.witnesses))
        return dict(bases=list(map(hex, self.bases)), minimum_bounds=[lower, len(self.bases)],
                    groups=[[self.groups.paths[b.bit_length() - 1] for b in bits(unit)]
                            for unit in self.groups.units],
                    dominated_by=[(hex(y), hex(x)) for y, x in self.deleted],
                    witnesses={hex(x): self.names(m) for x, m in self.witnesses.items()},
                    parser=self.parser, work=self.work, available=list(self.roots))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("old", "new", "target"):
        parser.add_argument(key)
    batch = parser.add_mutually_exclusive_group()
    batch.add_argument("--all", action="store_true")
    batch.add_argument("--root", action="append", default=[])
    args = parser.parse_args()
    refs = [args.old, args.new, args.target]
    service = Overlay(*(read_snapshot(ref) for ref in refs))
    answer = service.answer(list(service.roots) if args.all else args.root)
    print(json.dumps(dict(refs=refs, answer=answer, **service.summary()), sort_keys=True))


if __name__ == "__main__":
    main()
