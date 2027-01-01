"""Exact additive decomposition of repeated-file pair counts."""
from collections import Counter
from itertools import combinations, product
from math import prod

from localchoice import assemble
from progress import _bits


def dot(a,b):
    if len(a)>len(b):
        a,b = b,a
    return sum(x*b.get(i,0) for i,x in a.items())


def score(v):
    return sum(x*(x-1)//2 for x in v.values())


def generators(window, masks):
    """One path per vertex, one signed discrepancy per extra arc."""
    reached = {window.start:Counter()}
    result = []
    for u,v in sorted(window.edges):
        x = reached[u].copy()
        x.update(_bits(masks[u,v]))
        if v not in reached:
            reached[v] = x
        else:
            x.subtract(reached[v])
            if any(x.values()):
                result.append({k:n for k,n in x.items() if n})
    return result


def interactions(windows,masks):
    active = {k:v for k,v in windows.items() if v.count>1}
    vectors = {k:generators(v,masks) for k,v in active.items()}
    graph = {k:set() for k in active}
    for a,b in combinations(graph,2):
        if any(dot(x,y) for x in vectors[a] for y in vectors[b]):
            graph[a].add(b)
            graph[b].add(a)
    return graph


def components(graph):
    rest = set(graph)
    while rest:
        todo = [min(rest)]
        part = []
        while todo:
            i = todo.pop()
            if i in rest:
                rest.remove(i)
                part.append(i)
                todo.extend(graph[i] & rest)
        yield tuple(sorted(part))


def alternatives(window,masks):
    out = {}
    for a,b in sorted(window.edges):
        out.setdefault(a,[]).append(b)
    pending = [((window.start,),Counter())]
    while pending:
        p,d = pending.pop()
        if p[-1]==window.stop:
            yield p,d
            continue
        for b in reversed(out[p[-1]]):
            row = d.copy()
            row.update(_bits(masks[p[-1],b]))
            pending.append((p+(b,),row))


def touches(path,masks):
    return Counter(f for e in zip(path,path[1:]) for f in _bits(masks[e]))


def minimize(windows,masks,*,limit=25000):
    """Return minimum, multiplicity, one route, and local combination count."""
    graph = interactions(windows,masks)
    parts = list(components(graph))
    work = sum(prod(windows[k].count for k in part) for part in parts)
    if work>limit:
        raise OverflowError("combinations")
    base = touches((-1,)+assemble(windows,{}),masks)
    start = value = score(base)
    choices = {}
    count = 1
    for part in parts:
        other = base.copy()
        for k in part:
            other.subtract(touches(windows[k].first(),masks))
        lowest = None
        ways = 0
        for group in product(*(alternatives(windows[k],masks) for k in part)):
            x = other.copy()
            for p,d in group:
                x.update(d)
            cost = score(x)
            if lowest is None or cost<lowest:
                lowest, ways = cost, 0
                for k,(p,_) in zip(part,group):
                    choices[k] = p
            if cost==lowest:
                ways += 1
        value += lowest-start
        count *= ways
    return value,count,assemble(windows,choices),work
