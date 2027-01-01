"""Minimum nonadaptive equality probes for two orders or one variable price."""

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, groupby, product
from operator import itemgetter

from surgery import compile_index


class _Forest:
    def __init__(self):
        self.parent = {}

    def root(self, x):
        while self.parent.setdefault(x, x) != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def add(self, a, b, rank):
        x, y = self.root(a), self.root(b)
        self.parent[x] = y
        return x != y


def _hierarchy(index):
    # Each merge uses its own children as vertices. A new child ID for
    # the parent keeps different local graphic matroids disjoint.
    owner = list(range(index.slots))
    members = [[i] for i in owner]
    out = {}
    for rank, batch in groupby(index.edges, itemgetter(2)):
        f = _Forest()
        for a, b, _ in batch:
            f.add(owner[a], owner[b], rank)
        groups = defaultdict(list)
        for child in f.parent:
            groups[f.root(child)].append(child)
        for group in groups.values():
            for a, b in combinations(group, 2):
                for i, j in product(members[a], members[b]):
                    out[min(i, j), max(i, j)] = (a, b, rank)
            block = [i for a in group for i in members[a]]
            for i in block:
                owner[i] = len(members)
            members.append(block)
    return out


def _circuits(side, chosen, rest):
    adj = defaultdict(list)
    for e in sorted(chosen):
        a, b, _ = side[e]
        adj[a].append((b, e))
        adj[b].append((a, e))
    parent, depth, trees = {}, {}, _Forest()
    for u in adj:
        if u in depth:
            continue
        stack = [u]
        depth[u] = 0
        while stack:
            a = stack.pop()
            for b, e in adj[a]:
                if b not in depth:
                    depth[b] = depth[a] + 1
                    parent[b] = a, e
                    trees.add(a, b, 0)
                    stack.append(b)
    for e in rest:
        a, b, _ = side[e]
        if trees.root(a) != trees.root(b):
            yield e, None
            continue
        path = []
        while a != b:
            if depth[a] < depth[b]:
                a, b = b, a
            a, edge = parent[a]
            path.append(edge)
        yield e, path


def _rank(side, edges):
    forest = _Forest()
    return sum(forest.add(*side[e]) for e in edges)


def _intersect(left, right, paths):
    shared = left.keys() & right.keys()
    chosen = set()
    f, g = _Forest(), _Forest()
    first, second = paths
    for e in sorted(shared, key=lambda e: (-(int(e in first) + int(e in second)), e)):
        a, b, _ = left[e]
        c, d, _ = right[e]
        if f.root(a) != f.root(b) and g.root(c) != g.root(d):
            f.add(*left[e])
            g.add(*right[e])
            chosen.add(e)
    while True:
        rest = sorted(shared - chosen)
        prev = {}
        arcs = defaultdict(list)
        for e, path in _circuits(left, chosen, rest):
            if path is None:
                prev[e] = None
            else:
                for old in path:
                    arcs[old].append(e)
        sinks = set()
        for e, path in _circuits(right, chosen, rest):
            if path is None:
                sinks.add(e)
            else:
                arcs[e] = path
        queue = deque(prev)
        while queue:
            e = queue.popleft()
            if e in sinks:
                while e is not None:
                    chosen.symmetric_difference_update((e,))
                    e = prev[e]
                break
            for edge in arcs[e]:
                if edge not in prev:
                    prev[edge] = e
                    queue.append(edge)
        else:
            return chosen, frozenset(prev)


def _extend(index, side, chosen):
    f = _Forest()
    basis = {}
    for e in sorted(chosen):
        if not f.add(*side[e]):
            raise ValueError("dependent intersection")
        basis[e] = side[e][2]
    for a, b, rank in index.edges:
        e = min(a, b), max(a, b)
        if f.add(*side[e]):
            basis[e] = rank
    if len(basis) != len(index.edges):
        raise ValueError("invalid index")
    return basis


@dataclass(frozen=True)
class Shared:
    indices: tuple
    # Each physical pair appears exactly once, with its two optional ranks.
    probes: tuple
    reachable: frozenset

    def answers(self, equal):
        limits = [len(z.probes) if z.length_failure is None else z.length_failure
                  for z in self.indices]
        for a, b, left, right in self.probes:
            if not equal(a, b):
                if left is not None:
                    limits[0] = min(limits[0], left)
                if right is not None:
                    limits[1] = min(limits[1], right)
        return tuple(z.probes[k] if k < len(z.probes) else None
                     for z, k in zip(self.indices, limits))


def share(first, second):
    """Inputs are surgery.Index instances on the same physical positions."""
    if first.slots != second.slots:
        raise ValueError("different physical positions")
    left, right = _hierarchy(first), _hierarchy(second)
    paths = [{(min(a, b), max(a, b)) for a, b, _ in z.edges} for z in (first, second)]
    chosen, cut = _intersect(left, right, paths)
    common = left.keys() & right.keys()
    if _rank(left, common - cut) + _rank(right, cut) != len(chosen):
        raise ValueError("missing optimality certificate")
    x = _extend(first, left, chosen)
    y = _extend(second, right, chosen)
    probes = tuple((a, b, x.get((a, b)), y.get((a, b)))
                   for a, b in sorted(x.keys() | y.keys()))
    return Shared((first, second), probes, cut)


@dataclass(frozen=True)
class Reprice:
    graph: Shared
    name: object
    costs: tuple

    def lookup(self, answers, price):
        if type(price) is not int:
            raise ValueError("expected integer price")
        def score(mask):
            total = sum(price if i == self.name else c for i, c in self.costs if i in mask)
            tie = sum(1 << j for j, (i, _) in enumerate(self.costs) if i in mask)
            return total, tie, mask
        best = min((score(answer[1]) for answer in answers if answer is not None),
                   default=None)
        return None if best is None else (best[0], best[2])


def compile_price(first, second, choices, root, costs, name, *, storage=None,
                  max_shift=8192):
    """Use graph.answers(equal) once, then lookup(answers, price) repeatedly."""
    if name not in costs or any(type(c) is not int for c in costs.values()):
        raise ValueError("invalid costs")
    limit = 1 + sum(abs(c) for i, c in costs.items() if i != name)
    p, q = tuple(map(tuple, first)), tuple(map(tuple, second))
    storage = None if storage is None else tuple(storage)
    indices = [compile_index(p, q, choices, root, costs | {name: price},
                             storage=storage, max_shift=max_shift)
               for price in (-limit, limit)]
    return Reprice(share(*indices), name, tuple(costs.items()))
