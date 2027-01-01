"""Whole-job retention with coordinated future undo of named atoms."""

from collections import defaultdict, deque
from dataclasses import dataclass


def _close(nodes, adj):
    out = set(nodes)
    stack = list(out)
    while stack:
        i = stack.pop()
        for j in adj[i]:
            if j not in out:
                out.add(j)
                stack.append(j)
    return frozenset(out)


def _source_side(edges, source, sink):
    residual = defaultdict(lambda: defaultdict(int))
    for a, b, c in edges:
        residual[a][b] += c
        residual[b][a] += 0
    while True:
        predecessor = {source: None}
        queue = deque([source])
        while queue and sink not in predecessor:
            a = queue.popleft()
            for b, cap in residual[a].items():
                if cap and b not in predecessor:
                    predecessor[b] = a
                    queue.append(b)
        if sink not in predecessor:
            return set(predecessor)
        i = sink
        path = []
        while i != source:
            j = predecessor[i]
            path.append((j, i))
            i = j
        delta = min(residual[a][b] for a, b in path)
        for a, b in path:
            residual[a][b] -= delta
            residual[b][a] += delta


@dataclass(frozen=True)
class Retention:
    kept: frozenset
    granted: frozenset
    net: int


class History:
    def __init__(self, jobs, atoms):
        """Jobs are 0..jobs-1. Each atom is (birth or None, death or None)."""
        if type(jobs) is not int or jobs < 0:
            raise ValueError("invalid job count")
        self.jobs = jobs
        self.atoms = tuple(map(tuple, atoms))
        self.next = [set() for _ in range(jobs)]
        self.prev = [set() for _ in range(jobs)]
        forced = set()
        for b, d in self.atoms:
            self._mask(i for i in (b, d) if i is not None)
            if b is not None and d is not None:
                if b >= d:
                    raise ValueError("nonchronological death")
                self.next[b].add(d)
                self.prev[d].add(b)
            elif b is not None or d is not None:
                forced.add(d if b is None else b)
        self.core = _close(forced, self.next)

    def _mask(self, jobs):
        ids = frozenset(jobs)
        if any(type(i) is not int or not 0 <= i < self.jobs for i in ids):
            raise ValueError("invalid job")
        return ids

    def visible(self, active):
        active = self._mask(active)
        return tuple(i for i, (b, d) in enumerate(self.atoms)
                     if (b is None or b in active) and d not in active)

    def _required(self, undo):
        return {b for d in undo for b in self.prev[d] if b not in undo}

    def retain(self, permissions=()):
        """Least job set preserving the tip and every requested undo mask."""
        roots = set(self.core)
        for mask in permissions:
            roots.update(self._required(self._mask(mask)))
        return _close(roots, self.next)

    def policy(self, kept):
        """For a tip-preserving retention, return required undo predecessors."""
        kept = self._mask(kept)
        if not self.core <= kept or any(self.next[b] - kept for b in kept):
            raise ValueError("retention changes the tip")
        return tuple(frozenset(row - kept) for row in self.prev)

    def repair(self, kept, undo):
        return _close(self._mask(undo), self.policy(kept))

    def optimize(self, costs, offers):
        """offers consists of (undo mask, reward) pairs. Grants index this list."""
        costs = tuple(costs)
        offers = [(self._required(self._mask(s)), r) for s, r in offers]
        if len(costs) != self.jobs or any(type(c) is not int or c < 0 for c in costs):
            raise ValueError("expected nonnegative integer costs")
        if any(type(r) is not int or r < 0 for _, r in offers):
            raise ValueError("expected nonnegative integer rewards")
        n = self.jobs
        source, sink = -1, -2
        inf = 1 + sum(costs) + sum(r for _, r in offers)
        edges = []
        for i, c in enumerate(costs):
            if i not in self.core:
                edges.append((i, sink, c))
                edges.extend((i, j, inf) for j in self.next[i] - self.core)
        for k, (roots, reward) in enumerate(offers):
            need = roots - self.core
            if need and reward:
                edges.append((source, n+k, reward))
                edges.extend((n+k, b, inf) for b in need)
        side = _source_side(edges, source, sink)
        kept = self.core.union(i for i in side if 0 <= i < n)
        granted = frozenset(k for k, (roots, _) in enumerate(offers) if roots <= kept)
        net = sum(offers[k][1] for k in granted) - sum(costs[i] for i in kept)
        return Retention(kept, granted, net)
