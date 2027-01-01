"""Exact work, weighted span and repeated-touch frontier for a trimmed DAG."""
from collections import Counter
from functools import lru_cache
from typing import NamedTuple

from conditional import predict
from crosscost import dot,score
from floors import starts
from progress import _bits


class State(NamedTuple):
    work: int
    span: int
    pairs: int
    times: dict
    count: dict
    path: tuple


def triples(parents,masks,weights,*,incumbents=(),moves=40000,tests=2000000,look=3000000,arcs=5000000):
    end = len(parents)-1
    keys = [(u,v) for v,row in enumerate(parents) for u in row]
    out = {u:[] for u in range(-1,end+1)}
    for e,(i,j) in enumerate(keys):
        if (not -1<=i<j or type(masks[i,j]) is not int or masks[i,j]<0
                or type(weights[i,j]) is not int or weights[i,j]<0):
            raise ValueError("ordered edges, integer masks and nonnegative times required")
        out[i].append((j,e))
    if (any(not row for row in parents) or any(not out[i] for i in range(-1,end))
            or len(keys)!=len(set(keys))):
        raise ValueError("trimmed simple graph required")
    files = [tuple(_bits(masks[e])) for e in keys]
    floor = starts(keys,masks,weights)
    future,tail,hits = {end:0},{},{}
    low,high,extra,width = {end:Counter()},{end:Counter()},{},{end:{}}
    for i in reversed(range(-1,end)):
        future[i] = 0
        for j,e in out[i]:
            future[i] |= (1<<e)|future[j]
            hits[e] = tuple(f for f in _bits(future[j]) if masks[keys[f]] & masks[i,j])
            tail[e] = weights[i,j]+max((tail[f] for f in hits[e]),default=0)
            add = Counter(files[e])
            a,b = low[j]+add,high[j]+add
            low[i] = low[i]&a if i in low else a
            high[i] = high[i]|b if i in high else b
        width[i] = high[i]-low[i]
        for j,e in out[i]:
            extra[e] = low[j]+Counter(files[e])-low[i]

    counters = Counter()
    def spend(key,limit,n=1):
        counters[key] += n
        if counters[key]>limit:
            raise OverflowError((key,dict(counters)))

    @lru_cache(maxsize=50000)
    def support(i,terms):
        if not terms:
            return 0
        spend('arcs',arcs,len(out[i]))
        z = dict(terms)
        return max(dot(extra[e],z)+support(j,tuple((f,d) for f,d in terms if f in width[j]))
                   for j,e in out[i])

    def dominates(i,s,t):
        spend('tests',tests)
        if s.work>t.work:
            return False
        gap = t.pairs-s.pairs
        diff = [(f,d) for f in s.count if (d:=s.count[f]-t.count[f])]
        if sum(min(d,0)*width[i][f] for f,d in diff)>gap:
            return False
        if (sum(max(d,0)*width[i][f] for f,d in diff)>gap
                and support(i,tuple(diff))>gap):
            return False
        if s.span<=t.span and all(x<=t.times.get(e,0) for e,x in s.times.items()):
            return True
        if t.path not in predictions:
            spend('look',look,future[i].bit_count())
            predictions[t.path] = predict(i,t,future,keys,files,weights,floor)
        release,h = predictions[t.path]
        return s.span<=h and all(x<=release[e] or x+tail[e]<=h for e,x in s.times.items())

    seeds = []
    for path in incumbents:
        last = -1
        work = span = 0
        times = {}
        counts = Counter()
        for v in path:
            if type(v) is not int or v<0 or v>end or last not in parents[v]:
                raise ValueError("invalid incumbent")
            a = last,v
            tags = tuple(_bits(masks[a]))
            counts.update(tags)
            work += weights[a]
            finish = max((times.get(f,0) for f in tags),default=0)+weights[a]
            span = max(span,finish)
            for f in tags:
                times[f] = finish
            last = v
        if last!=end:
            raise ValueError("incomplete incumbent")
        seeds.append((work,span,score(counts)))

    cheap = {end:0}
    for i in reversed(range(-1,end)):
        cheap[i] = min(cheap[j]+weights[i,j] for j,e in out[i])
    local = {e:score(z) for e,z in extra.items()}

    @lru_cache(maxsize=20000)
    def lower(i,counts):
        if not counts:
            return 0
        spend('arcs',arcs,len(out[i]))
        c = dict(counts)
        best = None
        for j,e in out[i]:
            trial = (dot(extra[e],c)+local[e]+
                     lower(j,tuple((f,c[f]) for f in width[j])))
            best = trial if best is None else min(best,trial)
        return best

    def discard(i,s):
        work = s.work+cheap[i]
        prices = [z for z in seeds if z[0]<=work]
        if not prices:
            return False
        q = s.pairs+lower(i,tuple(s.count.items()))
        prices = [z for z in prices if z[2]<=q]
        if not prices:
            return False
        spend('look',look,future[i].bit_count())
        predictions[s.path] = predict(i,s,future,keys,files,weights,floor)
        h = predictions[s.path][1]
        return any(b<=h and (a,b,c)!=(work,h,q) for a,b,c in prices)

    pending = {-1:[State(0,0,score(low[-1]),{},
                         {f:low[-1][f] for f in width[-1]},())]}
    predictions = {}
    for i in range(-1,end):
        for s in pending.pop(i,[]):
            predictions.pop(s.path,None)
            for j,e in out[i]:
                spend('moves',moves)
                stop = max(s.times.get(e,0),floor[e])+weights[i,j]
                h = max(s.span,stop)
                ts = {f:x for f,x in s.times.items() if future[j]>>f&1}
                for f in hits[e]:
                    ts[f] = max(ts.get(f,0),stop)
                ts = {f:x for f,x in ts.items() if x>floor[f] and x+tail[f]>h}
                q = s.pairs+score(extra[e])+dot(s.count,extra[e])
                count = {f:s.count[f]+extra[e][f] for f in width[j]}
                fresh = State(s.work+weights[i,j],h,q,ts,count,s.path+(j,))
                if discard(j,fresh):
                    predictions.pop(fresh.path,None)
                    counters['discard'] += 1
                    continue
                row = pending.setdefault(j,[])
                if any(dominates(j,x,fresh) for x in row):
                    predictions.pop(fresh.path,None)
                    continue
                keep = []
                for x in row:
                    if dominates(j,fresh,x):
                        predictions.pop(x.path,None)
                    else:
                        keep.append(x)
                pending[j] = keep+[fresh]
                counters['peak'] = max(counters['peak'],len(keep)+1)
    support.cache_clear()
    lower.cache_clear()
    return sorted(pending[end],key=lambda s:s[:3]),dict(counters)
