"""Subgraph modes whose unrestricted path sets cover a finite route language."""
from functools import lru_cache
from dataclasses import dataclass

from progress import _bits


def safe(f, edges):
    """Compare all subgraph paths to the accepted paths in it."""
    if not edges <= f.allowed:
        raise ValueError("use edges from the given language")
    suffix = {-1:1}
    for v in sorted(f.parents):
        if v != -1:
            suffix[v] = sum(suffix[u] for u in f.parents[v] if (u,v) in edges)
    cnt = [0,1]
    for _,arcs in f.nodes[2:]:
        cnt.append(sum(cnt[k] for e,k in arcs if e in edges))
    return suffix[f.sink]==cnt[f.root]


@dataclass
class Language:
    nodes: list
    root: int
    sink: int
    allowed: set
    parents: dict


def prepare(f):
    parents = {v:set() for v in f.states}
    allowed = set()
    for _,arcs in f.nodes:
        for (u,v),_ in arcs:
            parents[v].add(u)
            allowed.add((u,v))
    return Language(f.nodes, f.root, f.cuts[-1], allowed, parents)


def partition(f, bundles, *, limit=2000000):
    """Minimize colors with every bundle fully admitted under one color."""
    if len(bundles)>16:
        raise OverflowError("bundles")
    size = 1 << len(bundles)
    possible = [True]*size
    steps = 0
    for s in range(1,size):
        if not all(possible[s ^ (1<<i)] for i in _bits(s)):
            possible[s] = False
            continue
        edges = set().union(*(bundles[i] for i in _bits(s)))
        possible[s] = safe(f,edges)

    @lru_cache(None)
    def solve(s):
        nonlocal steps
        if not s:
            return ()
        if possible[s]:
            return (s,)
        opt = None
        first = s & -s
        part = s
        while part:
            steps += 1
            if steps > limit:
                raise OverflowError("partitions")
            if part & first and possible[part]:
                rest = solve(s ^ part)
                if rest is not None and (opt is None or 1+len(rest)<len(opt)):
                    opt = (part,)+rest
            part = (part-1)&s
        return opt

    result = solve(size-1)
    return result,possible,steps


def packing(f, routes, *, limit=2000000):
    conflicts = [0]*len(routes)
    for i,a in enumerate(routes):
        for j in range(i):
            if not safe(f,a|routes[j]):
                conflicts[i] |= 1<<j
                conflicts[j] |= 1<<i

    best = ()
    steps = 0

    def visit(row, left):
        nonlocal best,steps
        steps += 1
        if steps>limit:
            raise OverflowError("clique")
        if len(row)>len(best):
            best = row
        while len(row)+left.bit_count()>len(best):
            low = left & -left
            left ^= low
            i = low.bit_length()-1
            visit(row+(i,),left & conflicts[i])
    visit((),(1<<len(routes))-1)
    return best,steps
