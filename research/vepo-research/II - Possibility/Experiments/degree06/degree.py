"""Exact degree and aggregate influence from distances of paired supplier runs."""
from collections import Counter
from math import comb


def certificate(distance):
    n = len(distance)-1
    faces, levels = [], []
    for k in range(n+1):
        faces.append(sum((-1)**d*comb(n-d,k-d)*distance[d] for d in range(k+1)))
        levels.append(sum(cnt * sum((-1)**j*comb(d,j)*comb(n-d,k-j)
                                    for j in range(k+1))
                          for d,cnt in enumerate(distance)))
    assert min(faces+levels)>=0 and sum(levels)==(1<<n)*distance[0]
    def top(weights):
        return max((i for i,w in enumerate(weights) if w),default=-1)
    assert top(faces)==top(levels)
    return dict(degree=top(faces),faces=faces,walsh=levels,distance=distance)


def analyze(blocks,n,r):
    assert n>=0 and r>0
    # For an event, fix the supplier bit across all its earlier occurrences.
    # Precompute suffix min/max for exact pruning of an interval overapproximation.
    base = [(0,0)]*n
    ev = []
    for bit,z,o in blocks:
        assert 0<=bit<n and not set(z+o)-{'P','F'}
        for b,s in enumerate((z,o)):
            if not s:
                continue
            options = [[(c,base[i][c]) for c in (0,1) if i!=bit or b==c]
                       for i in range(n)]
            low,high = r-len(s),r-1
            ranges = []
            for choices in reversed(options):
                ranges.append((low,high))
                low -= max(delta for c,delta in choices)
                high -= min(delta for c,delta in choices)
            if low<=0<=high:
                ev.append((s,options,ranges[::-1]))
        l,h=base[bit]
        base[bit]=(l+len(z),h+len(o))
    assert len(ev)<=128
    values = {v:[0]*(n+1) for v in ('P','F','U')}
    both = [0]*(n+1)
    visits = peak = 0
    for u,a,ra in ev:
        for v,b,rb in ev:
            dp = {(0,0,0):1}
            for i in range(n):
                layer = Counter()
                visits += len(dp)*len(a[i])*len(b[i])
                if visits>4000000:
                    raise OverflowError('visit limit')
                lo,hi = ra[i]
                low,high = rb[i]
                for (p,q,d),cnt in dp.items():
                    for x,s in a[i]:
                        if lo<=p+s<=hi:
                            for y,t in b[i]:
                                if low<=q+t<=high:
                                    layer[p+s,q+t,d+(x!=y)] += cnt
                if len(layer)>50000:
                    raise OverflowError('state limit')
                peak=max(peak,len(layer))
                dp=layer
            for (p,q,d),cnt in dp.items():
                both[d]+=cnt
                if u[r-p-1]==v[r-q-1]:
                    values[u[r-p-1]][d]+=cnt
    for d in range(n+1):
        values['U'][d]=comb(n,d)*((1<<n)-2*both[0])+both[d]
    assert all(min(a)>=0 and sum(a)==a[0]**2 for a in values.values())
    result={v:certificate(a) for v,a in values.items()}
    return result,dict(events=len(ev),visits=visits,peak=peak)
