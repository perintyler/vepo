from itertools import permutations,product,combinations
from functools import cache
from math import isqrt,comb
ops=0
def step():
    global ops
    assert ops<500000
    ops+=1
for n in range(2,5):
    cells=[(i,j) for i in range(n) for j in range(n)]
    def mask(S):
        return sum(1<<(i*n+j) for i,j in S)
    total=(1<<(n*n))-1
    diag=mask((i,i) for i in range(n))
    worlds=[mask(enumerate(p)) for p in permutations(range(n))]
    @cache
    def hit(edges):
        step()
        if not edges:return 0
        e=min(edges,key=int.bit_count)
        return 1+min(hit(tuple(x for x in edges if not x&b)) for b in (1<<i for i in range(e.bit_length()) if e>>i&1))
    @cache
    def remaining(first,answer):
        w=[p for p in worlds if p&first==answer]
        assert w
        return hit(tuple(sorted({p^q for i,p in enumerate(w) for q in w[:i]})))
    firsts=branches=0
    for first in range(1<<(n*n)):
        step()
        if any(first&diag&~p and not first&~diag&p for p in worlds):continue
        firsts+=1
        # branch on swapped positives in batch one, then optimal static batch
        for h in range(1,n//2+1):
            for pairs in combinations([(i,j) for i,j in cells if i!=j and first&mask([(i,j)])],h):
                if len(set(sum(pairs,())))!=2*h:continue
                step()
                branches+=1
                u={i for i,j in pairs}
                v={j for i,j in pairs}
                inc=first&mask((i,j) for i,j in cells if i in u or j in v)
                restricted=[p for p in worlds if p&mask(pairs)==mask(pairs)]
                worst=first.bit_count()+max(remaining(first,first&p) for p in restricted)
                assert worst>=inc.bit_count()+comb(n-h,2)
    print('trees',n,firsts,branches,ops,flush=True)
for n,r in ((4,3),(5,3)):
    back=[(i,j) for i in range(n) for j in range(i)]
    for when in product(range(r),repeat=len(back)):
        step()
        E=0
        data=[]
        for t in range(r):
            prev=sum(s>=t for s in when)
            post=sum(s>t for s in when)
            Q={p for p,s in zip(back,when) if s<=t}
            W=[p for p,s in zip(back,when) if s==t]
            for h in range(1,n//2+1):
                for P in combinations(W,h):
                    if len(set(sum(P,())))<2*h:continue
                    U,V=map(set,zip(*P))
                    E=max(E,sum(i in U or j in V for i,j in Q)+comb(n-h,2)-comb(n,2))
            data.append((prev,post))
        L=isqrt(2*E)+1
        assert all(a<=5*b+3*n*L for a,b in data)
    print('schedules',n,r,ops,flush=True)
