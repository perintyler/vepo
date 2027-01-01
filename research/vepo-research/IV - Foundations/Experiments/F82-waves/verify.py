from math import log2, log, comb
from random import Random
from collections import Counter
charged=0
def charge(n=1):
    global charged
    assert charged+n<=120000
    charged+=n
def H(p):
    return sum(-v*log2(v) for v in p if v)
def ratio(k,m):
    a=(m-1).bit_length()
    b=k-a
    return (log2(m)+b)/(log2(m)+b/m)
def optimum(k):
    # For each a, the derivative changes sign once at
    # m - 1 - ln m - b ln 2 = 0. Check the bracketing integers.
    best=(1,1)
    for a in range(1,k):
        lo=2**(a-1)+1
        if a>1 and best[0]>k/(a-1):break
        hi=2**a
        while lo<hi:
            charge()
            mid=(lo+hi)//2
            if mid-1-log(mid)<(k-a)*log(2):lo=mid+1
            else:hi=mid
        for m in (lo,lo-1):
            charge()
            best=max(best,(ratio(k,m),m))
    return best

rng=Random(82)
for k in range(2,14):
    charge((1<<k)-1)
    upper,m=optimum(k)
    assert abs(upper-max(ratio(k,t) for t in range(1,1<<k)))<1e-10
    for _ in range(100):
        a=rng.randrange(1,k)
        n=rng.randrange(1,1+min(30,1<<a))
        charge(n)
        p=[10**rng.uniform(-12,0) for j in range(n)]
        total=sum(p)
        p=[v/total for v in p]
        w=[(k-a)*v*rng.random() for v in p]
        assert (H(p)+sum(w))/(H(p)+max(w))<=upper+1e-10
print("upper",charged,flush=True)
def allocations(m,k,b):
    if m==1:
        if k<=b:yield [k]
        return
    for v in range(max(0,k-(m-1)*b),min(k,b)+1):
        for tail in allocations(m-1,k-v,b):yield [v]+tail
for k in range(2,10):
    upper,m=optimum(k)
    a=(m-1).bit_length()
    b=k-a
    # For the small construction use ordinary binary context indices.
    # Positive gated responses identify context. For zero only, group by
    # selected context bits and condition on this reply.
    best=0
    for mask in range(1<<a):
        for alloc in allocations(m,k-mask.bit_count(),b):
            charge()
            mass=Counter()
            for i,t in enumerate(alloc):mass[mask&i]+=2.0**(-t)/m
            rem=sum(2.0**(-t)/m*log2(mass[mask&i]*m*2**t) for i,t in enumerate(alloc))
            best=max(best,log2(m)+sum(alloc)/m-rem)
    target=log2(m)+b/m
    assert best+1e-10>=target
    print("small",k,m,round(best-target,6),charged,flush=True)
for a in range(4,11):
    codes=[x for x in range(1<<a) if (x&3)==0 or (x&12)==0]
    charge(a*len(codes))
    assert len(codes)==7*(1<<(a-4))
    present=set(codes)
    for j in range(a):assert sum((x^(1<<j)) in present for x in codes)>=1<<(a-2)
for j in (5,10,15,20,25,30,40,50):
    k=1<<j
    u,m=optimum(k)
    a=(m-1).bit_length()
    gap=2**(-8*k/m)/4
    print("scale",j,round(k/u-j,8),round(m/k,8),gap>a/m,charged)
print("constant",log2(log(2))+1/log(2))

