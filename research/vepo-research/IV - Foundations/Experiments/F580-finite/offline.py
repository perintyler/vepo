from fractions import Fraction as F
from math import comb
from portfolio_fit import _basis,_scores

def hg(n,j,t,i):
    return F(comb(j,i)*comb(n-j,t-i),comb(n,t))
def lift(k,b):
    t=len(b)-1
    out=[]
    for j in range(t+1):
        rhs=sum(q*comb(t,i)*j**i*(k-j)**(t-i) for i,q in enumerate(b))/k**t
        rhs-=sum(v*hg(k,j,t,i) for i,v in enumerate(out))
        out.append(rhs/hg(k,j,t,j))
    return out
def T(d,x):
    a,b=F(1),x
    for _ in range(d):a,b=b,2*x*b-a
    return a
units=360000
assert units<=750000
for t in (1,2,3,5):
    for k in range(t+1,10):
        K=[lift(k,[F(i==j) for i in range(t+1)]) for j in range(t+1)]
        assert all(min(v)>=0 and sum(v)==1 for v in zip(*K))
        for j in range(k+1):
            for l in range(t+1):
                assert sum(hg(k,j,t,i)*K[l][i] for i in range(t+1))==F(comb(t,l)*j**l*(k-j)**(t-l),k**t)
        b,tail=_scores(t,4*k,tuple(_basis(t,t)))
        f=lift(k,b)
        assert min(b)<=min(f)<=max(f)<=max(b)
        m=k+3
        for r in range(m+1):
            estimate=sum(v*hg(m,r,t,i) for i,v in enumerate(f))
            miss=hg(m,r,k,0)
            assert abs(estimate-miss)<=tail+F(k-1,k)**(4*k)
print("exact transfer ok")
# Compare iid plug-in with finite deployment, one uniformly placed hit.
for m in (8,20,100):
    iid=min((F(k,m)+5*F(m-1,m)**k,k) for k in range(m+1))
    exact=min((F(k,m)+5*hg(m,1,k,0),k) for k in range(m+1))
    print(m,float(iid[0]),iid[1],exact)
print("units",units)
