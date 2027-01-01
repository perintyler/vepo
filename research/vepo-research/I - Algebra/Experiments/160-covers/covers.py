"""Flat mixed programs and directed vertex-disjoint path partitions."""

from functools import cache

from events import _match
from guards import Guard, Leaf, Original, Plan, compile_edits, delete, move, put


def _paths(n, successor):
    sources = set(range(n))-set(successor.values())
    out = []
    for u in sorted(sources):
        path = [u]
        while path[-1] in successor:
            path.append(successor[path[-1]])
        out.append(tuple(path))
    if sum(map(len, out)) != n:
        raise ValueError("cyclic or inconsistent cover")
    return tuple(out)


def partition(n, arcs):
    """Use a maximum matching if acyclic, else exact subset DP."""
    edges = set(arcs)
    vertices = range(n)
    pairs = _match(vertices, vertices, lambda u, v: (u, v) in edges)
    try:
        return _paths(n, dict(pairs))
    except ValueError:
        pass

    @cache
    def best(mask, last):
        if not mask:
            return 0, ()
        return min((k + int((last, u) not in edges), (u,)+rest)
                   for u in vertices if mask & (1 << u)
                   for k, rest in [best(mask ^ (1 << u), u)])

    _, order = best((1 << n)-1, -1)
    best.cache_clear()
    return _paths(n, {u: v for u, v in zip(order, order[1:]) if (u, v) in edges})


class Network:
    """Paths s_v, t_v and b_uv indexed by vertices 0..n-1 and directed arcs."""

    def __init__(self, n, arcs):
        self.n = n
        self.arcs = sorted(set(arcs))
        if n < 0 or any(u == v or not (0 <= u < n and 0 <= v < n) for u, v in self.arcs):
            raise ValueError("expected a loopless digraph")
        self.s = [f's{i}'.encode() for i in range(n)]
        self.t = [f't{i}'.encode() for i in range(n)]
        self.b = {(u, v): f'b{u}-{v}'.encode() for u, v in self.arcs}
        self.i = [Leaf(0o100644, p) for p in self.s]
        self.o = [Leaf(0o100644, p) for p in self.t]
        old = {p: Guard.PRESENT for p in self.s} | dict(zip(self.t, self.o))
        new = dict(zip(self.s, self.i)) | {t: Original(s) for s, t in zip(self.s, self.t)}
        for (u, v), p in self.b.items():
            old[p], new[p] = self.i[v], self.o[u]
        self.plan = Plan(tuple(sorted(old)), tuple(sorted(old.items())), tuple(sorted(new.items())))

    def realize(self, paths):
        if sorted(v for path in paths for v in path) != list(range(self.n)):
            raise ValueError("expected partition")
        used, word = set(), []
        for path in paths:
            v = path[-1]
            word.extend((delete(self.t[v], self.o[v]), move(self.s[v], self.t[v])))
            for u in reversed(path[:-1]):
                p = self.b[u, v]
                word.extend((move(p, self.s[v], self.i[v]), move(self.t[u], p, self.o[u]),
                             move(self.s[u], self.t[u])))
                used.add(p)
                v = u
            word.append(put(self.s[v], self.i[v], Guard.ABSENT))
        for (u, v), p in self.b.items():
            if p not in used:
                word.append(put(p, self.o[u], self.i[v]))
        if compile_edits(word) != self.plan:
            raise AssertionError("invalid cover script")
        return tuple(word)

    def extract(self, atoms):
        """Given primitive atoms implementing this network, recover a partition."""
        if compile_edits(atoms) != self.plan:
            raise ValueError("inequivalent word")
        first, last = {}, {}
        for j, atom in enumerate(atoms):
            for p, _ in atom.inputs:
                first.setdefault(p, j)
            for p, _ in atom.outputs:
                last[p] = j
        succ = {u: v for (u, v), p in self.b.items()
                if first[self.t[u]] == last[p] and first[p] == last[self.s[v]]
                and first[self.s[v]] == last[self.t[v]]}
        paths = _paths(self.n, succ)
        if len(paths) + len(self.plan.roots) > len(atoms):
            raise AssertionError("charging bound")
        return paths
