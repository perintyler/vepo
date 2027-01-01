"""Integer threshold fixtures and asymmetric stress tests."""
from math import comb,cosh,exp,expm1,floor,log,prod,sinh
from random import Random
from collections import Counter
from fractions import Fraction
if not __debug__: raise RuntimeError
c=Counter(reserve=5000)
def tick(key,n=1):
    if c.total()+n>160000: raise RuntimeError("cap")
    c[key]+=n

def root(lam):
    lo,hi=0.,10.
    for _ in range(64):
        tick("bisect")
        mid=(lo+hi)/2
        if exp(-lam*sinh(mid))>-expm1(-2*mid):
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2

def full(h,n):
    tick("term",h+1)
    return Fraction(sum((-1)**k*comb(h,k)*(h-k)**n for k in range(h+1)),h**n)

def halves(h,a,b):
    m=h//2
    tick("term",(m+1)**2)
    base=[(-1)**j*comb(m,j) for j in range(m+1)]
    both=[(h-k)**a for k in range(h+1)]
    selected=[(m-k)**b for k in range(m+1)]
    one=sum(u*v*both[j+k]*selected[j] for j,u in enumerate(base) for k,v in enumerate(base))
    return 2*Fraction(one,h**a*m**b)-full(h,a)

def asym(p,b,d,lam):
    q=1-p
    u=p*exp(b/p)
    v=q*exp(d/q)
    s=q*exp(-b/q)
    t=p*exp(-d/p)
    return exp(-lam*(u+s))+exp(-lam*(v+t))-exp(-lam*(u+v))

rng=Random(37)
for z in (-2,-1,0,1,2,4):
    lam=exp(-z)
    x=root(lam)
    value=2*exp(-lam*cosh(x))-exp(-lam*exp(x))
    print("limit",z,"x",round(x,9),"zero",round(exp(-lam),9),"one",round(value,9))
    assert exp(-lam)<value<1
    assert abs(asym(.5,x/2,x/2,lam)-value)<1e-12
    for i in range(5000):
        tick("asymmetric")
        p=rng.uniform(.01,.99)
        b=rng.uniform(-2,3)
        d=rng.uniform(-2,3)
        if b+d<0: b,d=-b,-d
        assert asym(p,b,d,lam)<=value+1e-12

print("h m first deterministic-first single-wave halves")
x=root(1)
for h in (4,8,16,32,64,128,256):
    n=floor(h*log(h))
    b=round(h*x)
    vals=[full(h-1,n-1),full(h,n),halves(h,n-b,b)]
    assert all(0<=v<=1 for v in vals)
    print(h,n,n-b,*(round(float(v),8) for v in vals))

for n in range(2,9):
    for _ in range(36):
        a,b,d=[[rng.random()*3 for i in range(n)] for j in range(3)]
        total=0.
        for mask in range(2**n):
            tick("poisson")
            miss=[i for i in range(n) if mask>>i&1]
            mass=prod(exp(-v) if mask>>i&1 else -expm1(-v) for i,v in enumerate(a))
            total+=mass*max(prod(-expm1(-row[i]) for i in miss) for row in (b,d))
        def arm(r): return prod(-expm1(-x-y) for x,y in zip(a,r))
        assert total<=arm(b)+arm(d)-arm(map(min,b,d))+1e-12
print(c,c.total())

