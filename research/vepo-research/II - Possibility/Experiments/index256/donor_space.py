"""Count and navigate lexical file maps from trusted immutable Vepo snapshots."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
from math import prod

from atomic_groups import union
from line_edits import _HEAD, _USE, _lines, read_snapshot
from map_index import Index
from order_blocks import Work


class Lexical:
    """Preserve unambiguous declaration signatures observed with literal use rows."""

    def __init__(self, versions, work):
        self.work = work
        self.full = (1 << len(versions[0])) - 1 if versions else 0
        declarations = defaultdict(list)
        uses = defaultdict(int)
        for i, row in enumerate(versions):
            aliases = defaultdict(int)
            for j, buf in enumerate(row):
                aliases[buf] |= 1 << j
            for buf, mask in aliases.items():
                work.charge("bytes", len(buf))
                for line in _lines(buf):
                    work.charge("records", 1)
                    heads = {m.start(1) for m in _HEAD.finditer(line)}
                    for match in _USE.finditer(line):
                        work.charge("matches", 1, 1_000_000)
                        name = match[1]
                        if match.start(1) in heads:
                            declarations[name].append((i, line, mask))
                        else:
                            uses[name, i, line] |= mask

        self.boxes = set()
        self.unique = {}
        for name, sites in declarations.items():
            # Multiple occurrences in any one snapshot exempt the whole name.
            if union(m for i, r, m in sites).bit_count() != sum(m.bit_count() for i, r, m in sites):
                continue
            grouped = defaultdict(int)
            for i, line, mask in sites:
                grouped[i, line] |= mask
            self.unique[name] = grouped
            for (i, r, a), (j, s, b) in combinations(sites, 2):
                if i != j:
                    self._forbid({i: a, j: b})

        self.demands = []
        for (name, i, line), mask in uses.items():
            if name not in self.unique:
                continue
            providers = self.unique[name]
            if mask & ~union(providers.values()):
                work["exempt"] += 1
                continue
            self.demands.append((name, i, mask))
            # A violation selects the use and avoids every acceptable provider.
            bad = {i: mask}
            for (j, record), avail in providers.items():
                if mask & avail:
                    bad[j] = bad.get(j, self.full) & ~avail
            self._forbid(bad)
        work.update(names=len(declarations), unique=len(self.unique), uses=len(uses),
                    boxes=len(self.boxes))

    def _forbid(self, masks):
        self.work.charge("products", 1)
        if all(masks.values()):
            box = tuple(sorted((i, m) for i, m in masks.items() if m != self.full))
            if len(box) != 2:
                raise ValueError("lexical rule requires a nonbinary constraint")
            self.boxes.add(box)
            if len(self.boxes) > 200_000:
                raise OverflowError("too many forbidden products")

    def check(self, x):
        # Check the original observations without using any compiled tables.
        self.work.charge("validate", len(self.unique) + len(self.demands))
        chosen = {}
        for name, sites in self.unique.items():
            for (i, row), mask in sites.items():
                if mask >> x[i] & 1:
                    if name in chosen:
                        raise ValueError("duplicate declaration")
                    chosen[name] = mask
        for name, i, mask in self.demands:
            if mask >> x[i] & 1 and not mask & chosen.get(name, 0):
                raise ValueError("use lacks a matching declaration")


class Space:
    def __init__(self, snapshots):
        if not 1 <= len(snapshots) <= 16:
            raise ValueError("expected 1 to 16 donors")
        self.work = Work()
        self.paths = sorted(set().union(*snapshots))
        if len(self.paths) > 160:
            raise OverflowError("path limit")
        self.versions = [[s.get(p, b"") for s in snapshots] for p in self.paths]
        self.rule = Lexical(self.versions, self.work)
        self.index = Index(self.versions, sorted(self.rule.boxes), self.work)
        self.all = self.index.solve(lambda i, v: 0)
        self.width = len(snapshots)

    def donor(self, j):
        if type(j) is not int or not 0 <= j < self.width:
            raise ValueError("invalid donor index")
        return tuple(row.index(row[j]) for row in self.versions)

    def check(self, x):
        if len(x) != len(self.paths) or any(type(a) is not int or not 0 <= a < self.width
                                            for a in x):
            raise ValueError("invalid donor vector")
        self.rule.check(x)

    def batches(self, x, y):
        """A smallest possible maximum batch, with each differing path changed once."""
        self.check(x)
        self.check(y)
        changed = [i for i, row in enumerate(self.versions) if row[x[i]] != row[y[i]]]
        # An old i incompatible with new j means i must switch no later than j.
        pred = {j: {j} for j in changed}
        for i in changed:
            for j, supports in self.index.edges[i].items():
                if j in pred and not supports[x[i]] >> y[j] & 1:
                    pred[j].add(i)
        for k in changed:
            for j in changed:
                if k in pred[j]:
                    pred[j].update(pred[k])
        groups = defaultdict(list)
        for i in changed:
            groups[frozenset(pred[i])].append(i)
        # Strictly ordered groups have strictly increasing predecessor counts.
        steps = sorted(groups.values(), key=lambda group: len(pred[group[0]]))
        current = list(x)
        for step in steps:
            for i in step:
                current[i] = y[i]
            self.check(current)
        return steps

    def report(self, goal=None, rank=0, start=None):
        extra = 0
        result = self.all
        if goal is not None:
            extra = sum(bool(goal[p]) for p in goal.keys() - set(self.paths))
            result = self.index.solve(lambda i, v: int(v != goal.get(self.paths[i], b"")))
        x = result.pick(rank)
        self.check(x)
        out = dict(paths=self.paths, choices=x, rank=rank, ties=result.count,
                   maps=self.all.count, unrestricted=prod(m.bit_count() for m in self.index.domains))
        if goal is not None:
            out["mismatches"] = result.cost + extra
        if start is not None:
            steps = self.batches(self.donor(start), x)
            out.update(start=start, batches=steps, minimum_peak=max(map(len, steps), default=0))
        out["work"] = dict(self.work)
        return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("refs", nargs="+", help="ordered full Git or Delta IDs")
    parser.add_argument("--goal", help="minimize differing Rust paths from this full ID")
    parser.add_argument("--rank", type=int, default=0)
    parser.add_argument("--start", type=int, help="route from this zero-based donor")
    args = parser.parse_args()
    if len(args.refs) > 16:
        parser.error("at most 16 donors")
    space = Space([read_snapshot(ref) for ref in args.refs])
    goal = read_snapshot(args.goal) if args.goal is not None else None
    print(json.dumps(dict(refs=args.refs, goal=args.goal,
                          **space.report(goal, args.rank, args.start)), sort_keys=True))


if __name__ == "__main__":
    main()

