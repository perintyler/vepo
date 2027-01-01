"""Exact budget curves by memoized backward max-plus substitution."""
from math import inf

from progress import _bits
from stairs import combine

HEIGHT, CONSTANT = -1, -2


def bounds(parents, masks, weights):
    lo, hi, cheap = {-1:{}}, {-1:{}}, {-1:0}
    files = {}
    for j, row in enumerate(parents):
        for i in row:
            e = i,j
            w = weights[e]
            if not -1 <= i < j or masks[e] < 0 or w < 0 or type(w) is not int:
                raise ValueError("edge")
            if i not in cheap:
                continue
            cheap[j] = min(cheap.get(j, inf), cheap[i]+w)
            touched = files[e] = tuple(_bits(masks[e]))
            for table, op in ((lo,min), (hi,max)):
                r = table[i].copy()
                t = max((r.get(f,0) for f in touched), default=0)+w
                for f in touched:
                    r[f] = t
                r[HEIGHT] = max(r.get(HEIGHT,0), t)
                if j in table:
                    s = table[j]
                    r = {f:op(r.get(f,0),s.get(f,0)) for f in r.keys() | s.keys()}
                table[j] = r
    return lo, hi, cheap, files


def curve(parents, masks, weights, *, shift=True, clip=True, keys=60000,
          moves=150000, terms=2000000, entries=3000000):
    """Unconstrained source-to-sink Pareto pairs. No seed or path witness needed."""
    lo, hi, cheap, files = bounds(parents,masks,weights)
    memo = {}
    count = visits = retained = charged = hits = 0

    def stats():
        return count, visits, retained, charged, hits

    def query(v, d):
        nonlocal count, visits, retained, charged, hits
        if v == -1:
            return ((0, max(d.values())),)
        base = d.pop(CONSTANT, -inf)
        if clip:
            low, high = lo[v], hi[v]
            base = max(base, max((low.get(i,0)+x for i,x in d.items()), default=-inf))
            d = {i:x for i,x in d.items() if high.get(i,0)+x > base}
        if not d:
            return ((cheap[v], base),)
        delta = max(d.values()) if shift else 0
        key = v, tuple(sorted((i,x-delta) for i,x in d.items()))
        if key in memo:
            hits += 1
        else:
            count += 1
            retained += len(d)
            if count > keys or retained > terms:
                raise OverflowError(("table",stats()))
            best = ()
            for u in parents[v]:
                if u not in cheap:
                    continue
                visits += 1
                if visits > moves:
                    raise OverflowError(("moves",stats()))
                e = u,v
                w = weights[e]
                pred = dict(key[1])
                h = pred.get(HEIGHT,-inf)
                x = h
                for i in files[e]:
                    x = max(x,pred.pop(i,-inf))
                if x != -inf and x+w > h:
                    if files[e]:
                        for i in files[e]:
                            pred[i] = x+w
                    else:
                        pred[CONSTANT] = x+w
                prior = query(u,pred)
                charged += len(best)+len(prior)
                if charged > entries:
                    raise OverflowError(("curves",stats()))
                best = combine(best,tuple((c+w,y) for c,y in prior),min)
            memo[key] = best
        out = []
        for c, y in memo[key]:
            out.append((c,max(base,y+delta)))
            if y+delta <= base:
                break
        return tuple(out)

    sink = len(parents)-1
    result = query(sink,{HEIGHT:0}) if sink in cheap else ()
    return result, stats()
