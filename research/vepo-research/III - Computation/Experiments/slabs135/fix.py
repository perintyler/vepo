from functools import cache
from collections import Counter
import sys
print(sys.version)
ct=Counter()
@cache
def E(p,d,k):
    if not d or p<=k:return 0
    if k==1:return B(p,d)
    return min(max(q-1+E(p-1,d-1,k),E(p-q,d,k-1)) for q in range(1,p+1))
def B(p,d):
    s=min(p,d)
    return s*p-s*(s+1)//2
def G(n,p,d):
    return n*B(p,d)+(n-1)*min(p,d)
@cache
def F(n,p,d):
    if not d or not p:return (0,0,0)
    opts=[]
    for q in range(1,p+1):
        t=p-q
        for r in (1,n):
            assert ct['splits']<3500000
            fail=r*q-1+F(n,p-1,d-1)[0] if p>1 and d>1 else r*q-1
            success=G(n,t,d)
            if r==1:success+=n*q*min(d,t)+q*(d<t)
            opts.append((max(fail,success),q,r))
            ct['splits']+=1
    return min(opts)

from math import sqrt
for n in range(2,13):
    for p in range(1,51):
        for d in range(p+1):
            a,q,r=F(n,p,d)
            assert (a==B(p,d))==(n*p>=B(p,d)+1),(n,p,d,a,q,r)
            ct['exact']+=1
for n in (2,3,4,6,12):
    lam=min(n*(3-sqrt(5))/2,(sqrt(1+4*n*n)-1)/(2*n))
    for p in (32,128,512):
        a,q,r=F(n,p,p)
        assert abs(a-lam*p*p/2)<=n*p
        print(n,p,a,r,q,'leading',round(lam/2,6),'observed',round(a/(p*p),6))
print(ct)
assert ct['splits']<=3500000

