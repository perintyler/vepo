"""Erasure-tolerant evidence for small author networks."""

from collections import defaultdict
from itertools import combinations

from checkpoints import line
from consortium import Groups


def _split(mask, u, v):
    return (mask >> u ^ mask >> v) & 1


def cuts(k, edges, r):
    """Bit masks excluding the last author, ordered numerically including zero."""
    if k < 1 or r < 1:
        raise ValueError("dimensions")
    c = [0]*(1 << (k-1))
    for u, v in edges:
        if not 0 <= u < k or not 0 <= v < k:
            raise ValueError("author")
        for s in range(1, len(c)):
            if c[s] < r:
                c[s] += _split(s, u, v)
    return tuple(c)


def quotient(k, c, r):
    """Recover contraction classes for any valid clipped signature."""
    groups = defaultdict(list)
    for u in range(k):
        groups[tuple((s >> u) & 1 for s, w in enumerate(c) if w < r)].append(u)
    return tuple(map(tuple, groups.values()))


def reconstruct(k, c, r):
    """Return quotient classes and sorted loopless multiedges on class indices.

    Input must be the signature of some graph. Exhaustive over cuts.
    """
    if r not in (1, 2, 3):
        raise ValueError("not uniquely reconstructible in general")
    classes = quotient(k, c, r)
    reps = [g[0] for g in classes]
    components = defaultdict(list)
    for t, v in enumerate(reps):
        components[tuple(s >> v & 1 for s, w in enumerate(c) if w == 0)].append(t)
    out = []
    for group in components.values():
        # Restrict to splits of this connected component alone.
        local = {}
        for s, weight in enumerate(c):
            if weight >= r:
                continue
            mask = sum(((s >> reps[t]) & 1) << t for t in group)
            if mask >> group[0] & 1:
                mask ^= sum(1 << t for t in group)
            if mask:
                local[mask] = min(weight, local.get(mask, r))
        bridges = {s for s in local if local[s] == 1}
        bonds = local.keys() - {a ^ b for a, b in combinations(bridges, 2)}
        dist = {(u, v): sum(_split(s, u, v) for s in bonds)
                for u in group for v in group}
        near = defaultdict(set)
        for u, v in combinations(group, 2):
            if not any(dist[u, v] == dist[u, w]+dist[w, v]
                       for w in group if w != u and w != v):
                near[u].add(v)
                near[v].add(u)
        for u, v in combinations(group, 2):
            if v in near[u]:
                size = 2+len(near[u] & near[v])
                if dist[u, v] == size-1:
                    out.append((u, v))
                    if size == 2 and not any(_split(s, u, v) for s in bridges):
                        out.append((u, v))
    return classes, tuple(sorted(out))


def recent(k, probes, r):
    """Input triples (time,u,v) newest first. Preserve every suffix signature."""
    layers = [Groups(k) for _ in range(r)]
    return [(t, u, v) for t, u, v in probes if any(g.join(u, v) for g in layers)]


def check(k, frames, probes, r):
    """Return first deficient minimal lifetime or None."""
    buckets = [[] for _ in frames]
    for t, u, v in probes:
        if not (0 <= t < len(frames) and 0 <= u < k and 0 <= v < k):
            raise ValueError("probe")
        buckets[t].append((t, u, v))
    saved = []
    start = 0
    for a, b in line(frames, [1]*len(frames)).kernels:
        new = [e for t in range(b, start-1, -1) for e in buckets[t]]
        saved = recent(k, new+saved, r)
        c = cuts(k, ((u, v) for t, u, v in saved if t >= a), r)
        if any(w < r for w in c[1:]):
            return a, b
        start = b+1
    return None
