import math,sys,itertools
from fractions import Fraction as F
from math import comb,exp,log,log1p
from functools import cache
print(sys.version)
steps=checks=0
@cache
def dp(s,n,B,r):
    global steps
    N=n+sum(s)
    if not r or not s:return F(N)
    dist={}
    assert steps+math.prod(x+1 for x in s+(n,))<=2000000
    for v in itertools.product(*(range(x+1) for x in s+(n,))):
        steps+=1
        q=sum(v)
        if q==0:continue
        rest=tuple(x for x,y in zip(s,v) if y==0)
        p=math.prod(comb(x,y) for x,y in zip(s+(n,),v))
        mass,cost=dist.get(q,(0,0))
        dist[q]=mass+p,cost+p*(v[-1]+dp(rest,n-v[-1],B,r-1))
    assert all(v[0]==comb(N,q) for q,v in dist.items())
    return min(F(N),min(q*B+F(cost,mass) for q,(mass,cost) in dist.items()))
def geom(N,B,R,m,U):
    global checks
    checks+=1
    assert checks<=1000000
    f=(N/B)**(1/(R+1))
    h=min(R,log(f))
    g=f*exp(h/R)
    p=0
    cost=0
    for j in range(1,R+1):
        t=min(1,g**j*exp(-U*h)/N)
        cost+=B*m*(t-p)*exp((m-1)*log1p(-p))
        p=t
    return cost+(m*exp(m*log1p(-p)) if p<1 else 0)
for s,n,B in [((1,)*6,0,2),((64,),0,1),((1,3,9,27),0,1),
              ((2,4,8,16),2,2),((4,16,64),0,1),((8,64),0,1),((3,6,12),5,3),
              ((1,2,3,8),8,4),((1,2,4,8,16),0,1)]:
    opt=n+sum(min(x,B) for x in s)
    N=n+sum(s)
    prev=N
    for R in (1,2,3):
        V=dp(s,n,B,R)
        def fixed(U):
            tot=sum(geom(N,B,R,m,U) for m in s)
            return tot+n*(geom(N,B,R,1,U)-1)/(B-1)*B+n if n else tot
        plain=fixed(1)
        shifted=sum(fixed((j+.5)/256) for j in range(256))/256
        assert opt<=V<=prev and float(V)<=min(shifted,plain)+1e-8
        prev=V
        print('classes bad B R opt adaptiveRatio endpointRatio meanRatio',s,n,B,R,opt,round(float(V/opt),5),round(plain/opt,5),round(shifted/opt,5))
for R in [1,2,4,8,16,32]:
    for f in [2,8,64,4096]:
        N=f**(R+1)
        grid=sorted({max(1,min(N,round(N**(j/65)))) for j in range(65)}|{N})
        ratio=max(sum(geom(N,1,R,m,(i+.5)/256) for i in range(256))/256 for m in grid)
        print('grid R f worst scale',R,f,ratio,f/min(R,1+log(f)))
print('steps',steps,'checks',checks,dp.cache_info())
