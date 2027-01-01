"""Compile a pointwise substitute for every legal grouped migration."""

from functools import lru_cache

from atomic_groups import union
from atomic_moves import insertion
from migration_check import require
from migration_order import Budget, Scheduler
from order_blocks import Work
from order_portfolio import peel
from products import bits
from workload_geometry import append_point, below_edge, cheaper


def prune(paths, le, work):
    kept = {}
    for label, order in paths.items():
        if any(le(other, label) for other in kept):
            continue
        kept = {k: q for k, q in kept.items() if not le(label, k)}
        kept[label] = order
        if len(kept) > 256:
            raise OverflowError("workload label width")
    work["width"] = max(work["width"], len(kept))
    work.charge("labels", len(kept), 350_000)
    return kept


def ideal_paths(groups, profiles, work):
    """At each ideal propagate antichains of maximal prefix vectors."""
    @lru_cache(maxsize=250_000)
    def le(a, b):
        work.charge("comparisons", len(a)*len(b))
        return cheaper(a, b)

    @lru_cache(maxsize=250_000)
    def add(label, v):
        work.charge("contacts", len(label))
        return append_point(label, v)

    layer = {0: {((0, 0, 0),): ()}}
    try:
        for _ in groups.ids:
            children = {}
            for x, paths in layer.items():
                for j in bits(groups.universe ^ x):
                    if groups.pred[j] & ~x:
                        continue
                    y = x | j
                    if y not in children:
                        work.charge("ideals", 1, 120_000)
                        children[y] = tuple(s.cost(y) for s in profiles), {}
                    point, row = children[y]
                    work.charge("extensions", len(paths))
                    for label, q in paths.items():
                        key = add(label, point)
                        if key not in row:
                            work.charge("temporary", 1, 350_000)
                            row[key] = q+(j,)
            layer = {y: prune(row, le, work) for y, (_, row) in children.items()}
        return layer[groups.universe]
    finally:
        le.cache_clear()
        add.cache_clear()


def envelope(profiles, order):
    label = ((0, 0, 0),)
    x = 0
    for j in order:
        x |= j
        label = append_point(label, tuple(s.cost(x) for s in profiles))
    return label


class Crossings:
    """Force misses before and after the last member of a core."""

    def __init__(self, groups, profiles, work):
        self.groups = groups
        self.profiles = profiles
        self.work = work
        self.index = []
        for s in profiles:
            work.charge("index", len(groups.ids)*2*len(s.old))
            self.index.append([
                {j: sum(1 << i for i, x in enumerate(row) if x & j)
                 for j in bits(groups.universe)} for row in (s.old, s.new)])
        self.rank = sorted(bits(groups.universe), key=lambda j: -sum(
            row[j].bit_count() for pair in self.index for row in pair))

    def prove(self, core, paths, seeds=()):
        """Optionally synthesize witnesses at uncovered complete assignments."""
        g, work = self.groups, self.work
        require(core > 0 and not core & ~g.universe)

        def visit(left, right, opened, blocked):
            work.charge("nodes", 1, 200_000)
            rows = list(zip(opened, blocked, self.index, strict=True))
            before = [(a & (b | v[j])).bit_count() for a, b, (_, v) in rows]
            after = [((a | u[j]) & b).bit_count() for a, b, (u, _) in rows]

            def covers(label):
                work.charge("tests", len(label))
                return all(below_edge(before, after, z) for z in label)

            if any(covers(label) for label in paths):
                return True
            if left | right | j == g.universe:
                work.charge("uncovered", 1, 10_000)
                for q in seeds:
                    order = tuple(b for b in q if b & left)+(j,)+tuple(b for b in q if b & right)
                    ids = [b.bit_length()-1 for b in order]
                    require(g.repair(ids) == ids)
                    label = envelope(self.profiles, order)
                    if covers(label):
                        work.charge("added", 1, 256)
                        paths[label] = order
                        return True
                return False
            k = next(b for b in self.rank if not b & (left | right | j))
            if not g.pred[k] & right:
                new = [a | u[k] for a, _, (u, _) in rows]
                if not visit(left | k, right, new, blocked):
                    return False
            if not g.succ[k] & left:
                new = [b | v[k] for _, b, (_, v) in rows]
                if not visit(left, right | k, opened, new):
                    return False
            return True

        for j in bits(core):
            left = (core ^ j) | g.pred[j]
            left |= union(g.pred[b] for b in bits(left))
            if left & j:
                continue
            right = g.succ[j]
            opened = [union(u[i] for i in bits(left)) for u, _ in self.index]
            blocked = [union(v[i] for i in bits(right)) for _, v in self.index]
            if not visit(left, right, opened, blocked):
                return False
        return True


def compile_paths(groups, profiles, work):
    if len(groups.ids) <= 20:
        return ideal_paths(groups, profiles, work), 0
    seeds = []
    for s in profiles:
        moves = Work()
        order, _ = insertion(groups, s.old, s.new, moves)
        work.update(moves)
        seeds.append(tuple(1 << i for i in order))
    paths = {envelope(profiles, q): q for q in seeds}
    work["initial"] = len(paths)
    s = profiles[0]
    core = peel(s)[1]
    pivot = max(bits(groups.universe), key=lambda j: min(s.cost(j), s.cost(groups.universe ^ j)))
    search = Crossings(groups, profiles, work)
    for candidate in dict.fromkeys([core, pivot]):
        if candidate and search.prove(candidate, paths, seeds):
            return prune(paths, cheaper, work), candidate
    raise OverflowError("uncovered workload crossing")
