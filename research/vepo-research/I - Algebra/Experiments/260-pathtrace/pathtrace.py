"""Exact guarded-support route optimization with persistent path witnesses."""
from math import inf

from offsets import bounds, HEIGHT, CONSTANT
from remap import compile_routes


def back(edge, demand, files, weights):
    pred = dict(demand)
    h = pred.get(HEIGHT, -inf)
    x = h
    for i in files[edge]:
        x = max(x, pred.pop(i, -inf))
    y = x+weights[edge]
    if y > h:
        for i in files[edge] or (CONSTANT,):
            pred[i] = y
    return pred


def restore(trace):
    path = []
    while trace is not None:
        v, trace = trace
        path.append(v)
    return tuple(reversed(path))


def solve(parents, masks, weights, *, keys=60000, moves=150000,
          terms=2000000, entries=3000000):
    lo, hi, cheap, files = bounds(parents,masks,weights)
    shortest = {-1: None}
    for j, row in enumerate(parents):
        if j in cheap:
            u = next(i for i in row if i in cheap and cheap[i]+weights[i,j]==cheap[j])
            shortest[j] = j, shortest[u]
    memo = {}
    count = visits = retained = points = hits = 0

    def stats():
        return count, visits, retained, points, hits

    def query(v,d):
        nonlocal count, visits, retained, points, hits
        low, high = lo[v], hi[v]
        base = max(low.get(i,0)+x for i,x in d.items())
        live = [(i,x) for i,x in d.items() if high.get(i,0)+x>base]
        if not live:
            return ((cheap[v],base,shortest[v]),)
        delta = max(x for i,x in live)
        key = v, tuple(sorted((i,x-delta) for i,x in live))
        if key in memo:
            hits += 1
        else:
            count += 1
            retained += len(live)
            if count > keys or retained > terms:
                raise OverflowError(("table",stats()))
            candidates = {}
            for u in parents[v]:
                if u not in cheap:
                    continue
                visits += 1
                if visits > moves:
                    raise OverflowError(("moves",stats()))
                e = u,v
                row = query(u,back(e,key[1],files,weights))
                points += len(row)
                if points > entries:
                    raise OverflowError(("points",stats()))
                for c,y,trace in row:
                    w = c+weights[e]
                    if w not in candidates or y<candidates[w][0]:
                        candidates[w] = y, trace
            best = []
            for c,(y,trace) in sorted(candidates.items()):
                if not best or y<best[-1][1]:
                    best.append((c,y,(v,trace)))
            memo[key] = best
        out = []
        for c,y,trace in memo[key]:
            out.append((c,max(base,y+delta),trace))
            if y+delta <= base:
                break
        return out

    sink = len(parents)-1
    result = query(sink,{HEIGHT:0}) if sink in cheap else ()
    return [(c,y,restore(trace)) for c,y,trace in result], stats()


def plan(parents,masks,weights,target,labels=None,**limits):
    """One original route per Pareto value after exact real-union filtering."""
    product = compile_routes(parents,masks,weights,target,
                             masks if labels is None else labels)
    rows, stats = solve(product.parents,product.masks,product.weights,**limits)
    return [(c,y,product.decode(path)) for c,y,path in rows], stats
