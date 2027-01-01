from fractions import Fraction as F
from math import comb,exp
units=250000+sum(80*(r+1)*33 for r in range(1,7))
assert units<=750000
def laws(r,t):
    # Small finite illustration of the lower, independent of upper regime.
    h=F(r,32*t)
    m=8192*r*t
    nodes=[h*F(i*i,r*r) for i in range(r+1)]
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
    assert 1-P[0]<=F(1,64) and 1-Q[d]<=F(1,64)
    assert all(sum(x*v**j for v,x in z.items())==0 for j in range(r+1))
    def panel(p):
        return [sum(v*comb(t,i)*u**i*(1-u)**(t-i) for u,v in p.items()) for i in range(t+1)]
    tv=sum(abs(x-y) for x,y in zip(panel(P),panel(Q)))/2
    upper=sum(comb(t,j)*(2*h)**j for j in range(r+1,t+1))
    assert 0<tv<=upper<F(1,4)**r
    print(r,m,float(tv),float(upper))
for r in range(1,7):laws(r,32)
def row(t,j):
    return [F(sum((-1)**a*comb(2*j,2*a)*comb(t-j,i-a)
                  for a in range(min(j,i)+1)),comb(t,i)) for i in range(t+1)]
for t in (4,8,16,32):
    for j in range(t//2+1):
        b=row(t,j)
        assert max(map(abs,b))<=10*exp(2*j*j/t)
        for k in range(9):
            u=F(k,8)
            x=1-2*u
            a,c=F(1),x
            for _ in range(j):a,c=c,2*x*c-a
            assert a==sum(v*comb(t,i)*u**i*(1-u)**(t-i) for i,v in enumerate(b))
print("units",units)
