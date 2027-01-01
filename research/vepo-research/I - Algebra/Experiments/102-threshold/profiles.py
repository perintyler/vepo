from threshold import Threshold
from single import Single
from collections import Counter
C=Counter()
for k in range(1,8):
    ranks=list(range(k))*3
    h=[(i,k+i+1) for i in range(k-1)]
    g=Threshold(ranks,h,2)
    a=Single(ranks,h,2,factor=False)
    for m in range(1<<k):
        f=[i for i in range(k) if not m>>i&1]
        assert g.fixed(f)==m
        for i in range(k):
            ff=f+([2*k+i+1] if i+1<k else [])
            expected=not m>>i&1
            assert (2*k+i in a.locations(ff))==expected
            C.update(bits=1)
        C.update(profiles=1)
print(C)
for n in (5,10,14,30,55):
    h=[(i,n+i,n+i+1) for i in range(n)]
    r=[(3*i+1)%7 for i in range(2*n+2)]
    g=Threshold(r,h,3)
    d=g.locations(range(n))
    a=Single(r,h,3,factor=False)
    if n<=14:assert d==a.locations(range(n))
    print(n,len(d),g.work,a.work)
