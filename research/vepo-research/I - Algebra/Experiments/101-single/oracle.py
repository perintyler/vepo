from single import Single
from footprints import Footprints
from random import Random
from collections import Counter
from itertools import combinations
rng=Random(1010)
C=Counter()
def peel(f,H):
    M={i:set.intersection(*(set(e) for e in H if i in e)) for i in f if any(i in e for e in H)}
    if len(M)<len(f):return False
    while f:
        for e in H:
            if f.intersection(e) and not any(M[j].intersection(e) for j in f.difference(e)):
                f=f.difference(e)
                break
        else:return False
    return True
def check(n,H,b,ranks=None):
    ext=ranks is None
    if ext:ranks=[0]*n
    a=Single(ranks,H,b)
    r=Single(ranks,H,b,factor=False)
    g=Footprints(ranks,H,b)
    C['systems']+=1
    for m in range(1<<(n-1 if ext else n)):
        f={i for i in range(n) if m>>i&1}
        d=a.locations(f)
        assert d==r.locations(f)
        if ext and all(len(e)==b for e in H):
            p=peel(f,H)
            if p==(n-1 in d):
                assert p and b>=3 and len(f)>=3,(n,H,f,p,d)
                if not C['peel_error']:print('first',n,H,f,d,flush=True)
                C['peel_error']+=1
            C['peel']+=1
        for x in set(range(n))-f:
            C['positions']+=1
            assert (x in d)==g.viable(f,[x]),(n,H,f,x,d)
            if x in d:
                C['safe']+=1
                for e in H:
                    y=a.leave(f,x,e)
                    if y is None:assert len(set(e)|{x})<=b
                    else:assert y in set(e)|{x} and g.viable(f.difference(e),[y])
                    C['replies']+=1
    C.update(a.work)
    C.update(plain=r.work['states'],generic=g.work['states'])
for n in range(3,6):
    E=list(combinations(range(n),3))
    for m in range(1<<len(E)):
        check(n+1,[e for i,e in enumerate(E) if m>>i&1],3)
print(C,flush=True)
check(8,[(0,3,4),(0,3,5),(1,5,4),(1,5,3),(2,4,6)],3)
for _ in range(90):
    n=rng.randint(4,8)
    b=rng.randint(2,min(4,n-1))
    E=list(combinations(range(n-1),b))
    H=rng.sample(E,rng.randint(1,min(10,len(E))))
    check(n,H,b)
    check(n,H+[(0,)],b,[rng.randrange(3) for _ in range(n)])
print(C)
