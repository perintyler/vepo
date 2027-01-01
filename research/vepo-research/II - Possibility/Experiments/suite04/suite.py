"""Exact file-wide line equality tests under binary choices, including repeated bits."""
from collections import defaultdict
from fractions import Fraction
from bisect import bisect_right


def independent(rows):
    """Retain original coefficient rows independent over the rationals."""
    pivots = {}
    for row in rows:
        reduced = list(map(Fraction, row))
        for i, vec in pivots.items():
            if reduced[i]:
                reduced = [a-reduced[i]*b for a,b in zip(reduced,vec)]
        for i,x in enumerate(reduced):
            if x:
                pivots[i] = [a/x for a in reduced]
                yield row
                break


def suite(blocks, tests, scores, budget, *, share=True):
    """(bit, tuple of lines if zero, tuple if one), (rank, expected) tests."""
    n = len(scores)
    if any(c<0 for c,g in scores) or budget<0:
        raise ValueError('negative charge or budget')
    work = dict(candidates=0, bounds=0, probes=0, visits=0, peak=1, retained=0,
                shifts=0, discarded=0, groups=0, dimension=0)
    by_rank = defaultdict(list)
    for r,w in tests:
        if r<1:
            raise ValueError('rank')
        by_rank[r].append(w)
    ranks = sorted(by_rank)
    last = max(ranks,default=0)
    coeff = [0]*n
    base = 0
    candidates, rows = [], []
    for j,(bit,z,o) in enumerate(blocks):
        if not 0<=bit<n:
            raise ValueError('owner')
        p = tuple(coeff)
        lo = base + sum(min(0,v) for v in p)
        hi = base + sum(max(0,v) for v in p)
        for b,word in enumerate((z,o)):
            work['bounds'] += 1
            low = lo-min(0,p[bit])+p[bit]*b
            high = hi-max(0,p[bit])+p[bit]*b
            if word and bisect_right(ranks,low) < bisect_right(ranks,high+len(word)):
                candidates.append((j,bit,b,word))
                rows.append(p)
        base += len(z)
        coeff[bit] += len(o)-len(z)
    work['candidates'] = len(candidates)
    rows.append(tuple(coeff))
    basis = list(independent(dict.fromkeys(rows)))
    d = work['dimension'] = len(basis)
    cols = [tuple(row[i] for row in basis) for i in range(n)]
    zero = (0,)*d

    def dp(allowed, score):
        paths = {zero:(1,0)}
        values = {zero:{0:(0,0)}} if score else {}
        for i,(cost,gain) in enumerate(scores):
            new, wins = {}, {}
            cells = 0
            for loc,(count,wit) in paths.items():
                for b in (0,1):
                    if not (allowed[i]>>b&1):
                        continue
                    dst = tuple(a+c for a,c in zip(loc,cols[i])) if b else loc
                    old = new.get(dst,(0,wit | (b<<i)))
                    new[dst] = old[0]+count, old[1]
                    points = values.get(loc,{})
                    work['visits'] += 1+len(points)
                    if len(new)>10000 or work['visits']>5000000:
                        raise OverflowError('DP cap')
                    for price,(v,m) in points.items():
                        c = price + cost*b
                        if c>budget:
                            continue
                        pool = wins.setdefault(dst,{})
                        val = (v+gain*b,m-(b<<i))
                        if c not in pool:
                            cells += 1
                            if cells > 100000:
                                raise OverflowError('score limit')
                        if c not in pool or val>pool[c]:
                            pool[c] = val
            work['peak'] = max(work['peak'],len(new))
            work['retained'] += cells
            paths,values = new,wins
        return paths,values

    shifts,_ = dp([3]*n,False)
    work['shifts'] = len(shifts)
    groups = defaultdict(list)
    for loc,(_,mask) in shifts.items():
        # One representative recovers all dependent rows, including constants.
        starts = []
        size = 0
        for bit,z,o in blocks:
            starts.append(size)
            size += len(o) if mask>>bit&1 else len(z)
        allow = [3]*n
        for j,bit,b,word in candidates:
            start = starts[j]
            for ri in range(bisect_right(ranks,start),bisect_right(ranks,start+len(word))):
                r = ranks[ri]
                work['probes'] += len(by_rank[r])
                if any(word[r-start-1]!=w for w in by_rank[r]):
                    allow[bit] &= ~(1<<b)
                    break
        if 0 in allow:
            work['discarded'] += 1
            continue
        groups[tuple(allow),None if share else loc].append((loc,last>size))
    work['groups'] = len(groups)
    counts = dict(P=0,U=0,F=1<<n)
    best = {}
    for (guard,_),targets in groups.items():
        ok,wins = dp(guard,any(not missing for _,missing in targets))
        for loc,missing in targets:
            count = ok.get(loc,(0,None))[0]
            counts['F'] -= count
            counts['U' if missing else 'P'] += count
            if not missing:
                for c,val in wins.get(loc,{}).items():
                    if c not in best or val>best[c]:
                        best[c] = val
    front = []
    for c,(g,m) in sorted(best.items()):
        if not front or g>front[-1][1]:
            front.append((c,g,-m))
    return counts,front,work
