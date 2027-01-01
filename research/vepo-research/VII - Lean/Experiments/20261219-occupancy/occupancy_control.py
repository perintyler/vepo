"""Integer cross-checks of occupancy moments and binary menu populations."""
from fractions import Fraction
from itertools import product
from math import comb


def rows(total,k):
    if k==0:
        if not total:
            yield ()
        return
    for m in range(total//k+1):
        for h in rows(total-m*k,k-1):
            yield (*h,m)


def forecast(h,b):
    T=sum(i*m for i,m in enumerate(h,1))
    return sum(m*(T**b-(T-i)**b) for i,m in enumerate(h,1))


def sides(k,T):
    base=k*2**(k-2)
    assert T>=base
    return tuple(tuple((comb(k,i) if i%2==parity else 0)+(T-base if i==1 else 0)
                       for i in range(1,k+1)) for parity in (0,1))


def entries(h):
    sizes=[i for i,a in enumerate(h,1) for _ in range(a)]
    return [j for j,m in enumerate(sizes) for _ in range(m)]


def expand(xs,W):
    n=len(xs)
    ms=[('0'*(n-i+x)+'1'+'0'*(i+1+W-x),'0') for i,x in enumerate(xs)]
    assert all(len(l)==n+W+2 and s=='0' for l,s in ms)
    result=[''.join(ws) for ws in product(*ms) if sum(map(len,ws))==2*n+W+1]
    assert result==['0'*(n+x)+'1'+'0'*(n+W-x) for x in xs]
    return result


if not __debug__:
    raise SystemExit("assertions required")
checked=0
for k in range(1,9):
    for T in range(1,23):
        partial,complete,known={},{},{}
        collision=False
        for h in rows(T,k):
            sig=tuple(forecast(h,b) for b in range(1,k+1))
            assert complete.setdefault(sig,h)==h
            assert known.setdefault((sum(h),sig[:-1]),h)==h
            prior=partial.setdefault(sig[:-1],h)
            if prior!=h:
                collision=True
                for i in range(1,k+1):
                    assert h[i-1]-prior[i-1]==(sum(prior)-sum(h))*(-1)**i*comb(k,i)
            checked+=1
        assert collision==(k>=2 and T>=k*2**(k-2))
print("exhaustive histograms",checked)
for k in range(2,15):
    for T in (k*2**(k-2),k*2**(k-2)+7):
        f,g=sides(k,T)
        assert all(forecast(f,b)==forecast(g,b) for b in range(k))
        assert forecast(f,k)!=forecast(g,k)
        if T<=16:
            for h in (f,g):
                ys=expand(entries(h),T)
                for b in range(k+1):
                    assert sum(len(set(z)) for z in product(ys,repeat=b))==forecast(h,b)
print("explicit thresholds through k=14, full menu products through k=4 at threshold")
a,b=(0,0,2,0),(2,0,0,1)
assert forecast(a,2)==forecast(b,2)
print("reference D3",Fraction(forecast(a,3),216),Fraction(forecast(b,3),216))
assert [Fraction(forecast(h,2),len(entries(h))**2)
        for h in ((2,0),(0,2))]==[Fraction(3,2)]*2
