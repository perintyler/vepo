from fractions import Fraction as Q
from functools import cache
from math import comb
from random import Random
from insurance import plan
used=0
def charge(n):
    global used
    assert used+n<=850000
    used+=n
def C(n,r):
    return comb(n,r) if 0<=r<=n else 0
def certificate(m,w):
    r=m//2
    b=(m-1)//w
    p=Q(comb(m,r),1<<m)
    @cache
    def f(j):
        charge(b)
        return Q(sum((-1)**(i+1)*comb(b,i)*C(m-w*i,j-w*i) for i in range(1,b+1)),comb(m,j))
    g=Q(b*sum((-1)**i*comb(b-1,i)*C(m-w-(w-1)*i,r-w-(w-1)*i) for i in range(b)),comb(m,r))
    a=1/(2-f(r)/2)
    diff=f(r)-f(r-1)
    assert 0<=diff<=f(r)*Q(w,r)
    def density(j,z):
        return 1+(-1)**abs(j-r)*(2*a-1-a*z*f(j))
    @cache
    def dp(t,y,z):
        charge(1)
        if t+(z!=None)==m:
            if y+(z==1)!=r:return 0
            if z is None:return density(y,0)+density(y,1)
            return density(y,z)+density(y+1,z)
        cost=dp(t+1,y+1,z)+dp(t+1,y,z)
        if z is None:cost=min(cost,dp(t,y,0)+dp(t,y,1))
        return cost
    avg=dp(0,0,None)/(2<<m)
    assert p>=avg>=p*(1-a*diff/2)
    bound=avg-a*p*(1-g/2)-p/2
    assert bound>=a*p*(2*g-f(r)-2*diff)/4
    print("prior",m,w,b,"positive",bound>0,"relative",round(float(bound/p),8))
for m,w in [(9,3),(11,3),(13,4),(31,4),(63,5),(101,6),(201,7)]:
    certificate(m,w)
rng=Random(341)
trials=0
for n in range(2,7):
    N=1<<n
    for r in range(n):
        ideal=Q(comb(n-1,r),N)
        edges=tuple(x for x in range(N) if x.bit_count()==r+1)
        for t in range(4):
            charge(n*4**n)
            w=[1]*N if not t else [rng.randrange(1,17) for _ in range(N)]
            tables=(None,)+tuple(tuple(w[x]+w[x|(1<<j)] for x in range(N) if x>>j&1==0) for j in range(1,n))
            value=plan(edges,tables).regret
            assert value<=ideal and (t or value==ideal)
            trials+=1
print("observed",trials)
print("units",used)

