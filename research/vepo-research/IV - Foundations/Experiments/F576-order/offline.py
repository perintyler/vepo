from fractions import Fraction as F
from math import comb

def laws(t,m):
    nodes=[F(i*i,t*t) for i in range(t+1)]
    d=F(1,m)
    z={d:F(1)}
    for u in nodes:
        v=F(1)
        for w in nodes:
            if w!=u:v*=(d-w)/(u-w)
        z[u]=-v
    s=sum(x for x in z.values() if x>0)
    P={x:-a/s for x,a in z.items() if a<0}
    Q={x:a/s for x,a in z.items() if a>0}
    assert 1-P[0]<=4*t*t*d and 1-Q[d]<=4*t*t*d
    def mean(p,j):return sum(v*u**j for u,v in p.items())
    assert all(mean(P,j)==mean(Q,j) for j in range(t+1))
    return P,Q
def costs(p,m):
    tail=dict(p)
    for k in range(m+1):
        yield F(k,m)+5*sum(tail.values())
        for u in tail:tail[u]*=1-u
def check(t,m):
    P,Q=laws(t,m)
    a,b=list(costs(P,m)),list(costs(Q,m))
    # Equal-prior lower also applies to randomized estimators.
    v=(min(x+y for x,y in zip(a,b))-min(a)-min(b))/2
    print(t,m,a.index(min(a)),b.index(min(b)),round(float(v),5))
    assert v>F(1,4)
def poly(u,k,t):
    x=1-2*u
    a,b=F(1),x
    total=comb(2*k,k)
    for i in range(1,min(k,t)+1):
        total+=2*b*comb(2*k,k-i)
        a,b=b,2*x*b-a
    return F(total,4**k)
cases=((1,196),(2,800),(3,1800))
units=sum(40*(t+2)*(m+1) for t,m in cases)+160000
assert units<=750000
for t,m in cases:check(t,m)
for k in range(1,25):
    for t in (0,2,5,10,k):
        tail=F(2*sum(comb(2*k,k-i) for i in range(t+1,k+1)),4**k)
        for j in range(17):
            u=F(j,16)
            assert abs(poly(u,k,t)-(1-u)**k)<=tail
print("units",units)
