from maxport import two
from triangular import price
from consider import contains,insert
from itertools import product,permutations
from progress import _bits
from flexible import layers
from causal import Causal
def orders(n):
    for d in product(range(1<<n),repeat=n):
        if any(not d[j]>>j&1 for j in range(n)):continue
        paths=[s for s in permutations(range(n)) if all(s.index(i)<=s.index(j) for j in s for i in _bits(d[j]))]
        if paths and all(not d[i]&~mask for mask in d for i in _bits(mask)):
            yield d,paths
counts=cases=checks=verified=0
def test(n,m):
    global counts,cases,checks,verified
    t=[0]*n+[1]*m
    A=list(orders(n))
    B=list(orders(m))
    for (a,_),(b,_) in product(A,B):
        if any(x>=2<<i for D in (a,b) for i,x in enumerate(D)):continue
        seen=set()
        for cells in product(range(1<<n),repeat=m):
            d=insert(a+tuple(x<<n for x in b),[(i,j+n) for j,c in enumerate(cells) for i in _bits(c)])
            if d in seen:continue
            seen.add(d)
            base=(1<<n)-1
            cases+=1
            best=[(99,99)]*(n+1)
            for x,paths in A:
                if not contains(x,a):continue
                for y,ys in B:
                    if not contains(y,b):continue
                    counts+=1
                    assert counts<=1000000
                    q=insert(d,[(i,j) for j,c in enumerate(x) for i in _bits(c)]+[(i+n,j+n) for j,c in enumerate(y) for i in _bits(c)])
                    rows={mask&((1<<n)-1) for mask in q[n:]}-{0}
                    cost=max(len({max(ranks[i] for i in _bits(m)) for m in rows}) for ranks in ({v:i for i,v in enumerate(s)} for s in paths))
                    score=(len(layers(q,())),sum((a^b).bit_count() for a,b in zip(d,q)))
                    for k in range(cost,n+1):best[k]=min(best[k],score)
            expected=best[min(n,2)][0]
            for height in range(1,n+m+1):
                z=two(d,base,height)
                assert z.exact and (z.jumps is not None)==(height>=expected)
                verified+=z.states
                checks+=1
                if z.jumps is not None:
                    q=insert(d,z.jumps)
                    assert len(layers(q,()))<=height and price(q,base).worst<=2
    print(n,m,cases,counts,checks,verified,flush=True)
for n,m in product(range(1,4),repeat=2):test(n,m)
