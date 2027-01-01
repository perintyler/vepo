from probe import audit_once,_decision,_unknown
from itertools import product,permutations
from functools import cache
from fractions import Fraction as F
from math import perm
from random import Random
from collections import Counter
C=Counter()
for n in range(7):
    for mask in range(1<<n):
        prior={i for i in range(n) if mask>>i&1}
        r=n-len(prior)
        out=set()
        for row in product(*(range(j) for j in range(r,0,-1))):
            it=iter(row)
            order=tuple(_unknown(n,prior,lambda _:next(it)))
            assert set(order)==set(range(n))-prior and len(order)==r
            out.add(order)
        assert len(out)==perm(r)
        C['orders']+=len(out)
print(C)
largest=F(0)
def exact(n,lo,hi,true):
    @cache
    def error(x,y):
        C['states']+=1
        a=perm(lo,x)*perm(n-lo,y)
        b=perm(hi,x)*perm(n-hi,y)
        yes,proof=_decision(n,lo,hi,x,y,a,b,10)
        if yes!=None:
            wrong=yes!=(true<=lo)
            assert not(proof and wrong)
            return F(wrong)
        v=F(0)
        if x<true:v+=F(true-x,n-x-y)*error(x+1,y)
        if y<n-true:v+=F(n-true-y,n-x-y)*error(x,y+1)
        return v
    result=error(0,0)
    error.cache_clear()
    return result
for k in range(6):
    n=1<<k
    for b in range((n-1)//8+1):
        for x in range(b+1):
            for y in range(n-((n+3)//4-b)+1):
                size=n-x-y
                lo=b-x
                hi=(n+3)//4-b-x
                for true in range(size+1):
                    if lo<true<hi:continue
                    v=exact(size,lo,hi,true)
                    assert v<=F(1,10)
                    largest=max(v,largest)
                    C['cases']+=1
print(C,largest,float(largest),flush=True)
rng=Random(840)
n=4096
for b in [0,128,256,448,511]:
    for true in [b,1024-b]:
        d=Counter()
        for _ in range(100):
            a=audit_once(12,b,lambda t:t>=true,rng.randrange,limit=500)
            d.update(probes=a.probes,abstain=a.accept is None,exact=a.exact,
                     wrong=a.accept is not None and a.accept!=(true==b))
        print(b,true,d)
