"""A rational menu comparison and scalar stress tests."""
from collections import Counter
from fractions import Fraction as F
from math import comb, exp, expm1, log, floor, ceil
from random import Random

if not __debug__:raise RuntimeError
count=Counter(reserve=5000)
def tick(key,n=1):
    if count.total()+n>160000:raise RuntimeError
    count[key]+=n

# exp(1/2) <= 1+1/2+(1/8)/(1-1/6) = 33/20.
x=F(1,8)*(1-F(2,3)**6)
y=x+x*x/2
assert 1+12*y+66*y*y > F(33,10)
print("overlap",comb(12,2),exp(-1.5)*(1+12*expm1(x)+66*expm1(x)**2),
      "partition ceiling",2/exp(1),"rational left",1+12*y+66*y*y)

def root(B):
    a,b=1.,B
    for _ in range(80):
        tick("scalar")
        x=(a+b)/2
        if x*log(x)>B:b=x
        else:a=x
    return (a+b)/2

rng=Random(38)
for power in (6,12,24,48,96,180):
    B=2.**power
    N=root(B)
    L=log(B)
    for z in (-1,0,1,3):
        b=(log(N)+z)/(log(N)+1)
        assert b>0
        def score(t,d):
            return t*(log(t)-d+z-1)+d*exp(B/t)
        target=B+(z-1)*N
        for d in [0,1/L,1,b,L,4*L]:
            tick("flat")
            assert abs(score(N,d)-target)<1e-11*B
        for k in range(1000):
            tick("convex")
            w=N*rng.uniform(.25,4)
            assert score(w,b)>=target-1e-11*B
        if z==0:print("power",power,"N",round(N,6),"reserve",round(b,7),
                      "target/B",round(target/B,8))
    n=ceil(N)
    for d in [.01,1/L,1,4*L]:
        tick("lists")
        threshold=d*exp((B+4*L)/n)
        assert abs(n*log(threshold/d)-B-4*L)<1e-10*B
        assert abs(threshold-n*d)<100*L**2+1e-11*B

for _ in range(10000):
    tick("transfer")
    loghmiss=rng.uniform(-30,30)
    x=rng.uniform(0,40)
    r=max(0,loghmiss-8)
    left=max(0,r-x)
    assert left<=exp(loghmiss-x-8)
    assert r+max(0,x-r)>=x-1e-12

for _ in range(5000):
    tick("partition")
    lam=rng.uniform(.01,3)
    extra=rng.uniform(.01,10)
    a=lam+extra
    r=[]
    rest=a
    for j in range(5):
        v=rng.random()*min(extra,rest)
        r.append(v)
        rest-=v
    assert exp(-a)*(1+sum(expm1(v) for v in r))<=exp(-lam)*(1+lam)+1e-12
print(count,count.total())

