from sweeps import Sweep
from parity import parts
from evidence import partition,join
from random import Random
from math import prod
from collections import Counter
rng=Random(151)
stats=Counter()
def bareiss(mat):
    a=[row[:] for row in mat]
    prev=sign=1
    n=len(a)
    for j in range(n-1):
        if not a[j][j]:
            r=next((i for i in range(j+1,n) if a[i][j]),None)
            if r is None:return 0
            a[j],a[r]=a[r],a[j]
            sign=-sign
        pivot=a[j][j]
        for i in range(j+1,n):
            for t in range(j+1,n):
                x=a[i][t]*pivot-a[j][t]*a[i][j]
                assert x%prev==0
                a[i][t]=x//prev
                stats['pivots']+=1
        prev=pivot
    return a[-1][-1]*sign
def test(p,merge,h,weighted=False):
    n=len(p)
    scores=([[rng.randrange(-3,5) for _ in p] for _ in range(h)] if weighted else [[0]*(n-1)+[1]]*h)
    m=Sweep(p,lambda a,b:merge(a,b)==b,h,scores if weighted else None)
    idx={v:i for i,v in enumerate(p)}
    mat=[[prod(s[idx[merge(a,b)]] for a,b,s in zip(x,reversed(y),scores)) for y in m.flags] for x in m.flags]
    d=m.determinant()
    assert d==bareiss(mat)
    for i,row in enumerate(mat):
        assert m.transform([int(j==i) for j in range(len(mat))])==tuple(row)
    if d:
        x=rng.choices(range(-13,15),k=len(mat))
        assert m.transform(m.transform(x),True)==tuple(x)
        stats['invertible']+=1
    stats['entries']+=len(mat)**2
    stats['cases']+=1
    return len(mat),d
for k,h in [(2,8),(3,1),(3,2),(3,3),(3,4),(3,6),(4,1),(4,2),(4,3),(5,1)]:
    p=sorted([partition(k,((i,m.index(x)) for i,x in enumerate(m))) for m in parts(k,k)],key=lambda a:-len(set(a)))
    n,d=test(p,join,h)
    assert d and all((d%prime==0)==(prime<k) for prime in [2,3,5,7,11])
    print(k,h,n,d,flush=True)
for h in range(1,5):
    test(range(3),max,h)
    for repeat in range(2):
        test(range(4),int.__or__,h,True)
        test(range(3),max,h,True)
print(stats)
