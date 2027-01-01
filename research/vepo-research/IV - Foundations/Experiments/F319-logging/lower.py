from fractions import Fraction as Q
from math import comb
used=0
for n in range(2,11):
    used+=n*(1<<n)
    assert used<=50000
    t=n//2
    a=Q(t,n)
    eps=Q(1,128)
    x=[u for u in range(1<<n) if u.bit_count()==t]
    P=[(1+16*eps*((u&1)-a))/len(x) for u in x]
    assert sum(P)==1
    q=[sum(v for u,v in zip(x,P) if not u>>i&1) for i in range(n)]
    shift=16*eps*a*(1-a)
    assert q==[1-a-shift]+[1-a+shift/(n-1)]*(n-1)
    assert q[1]-q[0]>2*eps
    raw=sum((p*len(x)-1)**2 for p in P)/len(x)
    flag=sum((z-(1-a))**2/(a*(1-a)) for z in q)/n
    assert flag*(n-1)==raw
print("exact divergence ratio n-1 through n=10, units",used)
