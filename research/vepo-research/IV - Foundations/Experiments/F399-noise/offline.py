from fractions import Fraction as F
from itertools import product,combinations
from random import Random
rng=Random(399)
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
for h in (2,4,8):
    V=list(product(range(h+1),repeat=2))
    G={(x,y):4*(x*x+y*y+(x-y)**2) for x,y in V}
    charge(2*h*h*len(V)*8)
    for i,j in product(range(h),repeat=2):
        for a,b,c in product(range(2),repeat=3):
            for first in (0,1):
                q=G[i,j]+a
                x=G[i+1,j]+b-q if first==0 else G[i+1,j+1]+c-G[i,j+1]-b
                y=G[i+1,j+1]+c-q-x
                for u,v in V:
                    if (u,v) in ((i,j),(i+1,j+1),(i+1-first,j+first)):continue
                    assert q+(u-i)*x+(v-j)*y<=G[u,v]
    print('all local planes',h)
for J in (6,7,8):
    H=2**J
    centers=list(range(H//4,3*H//4,3))
    q=4*J
    charge(q*(H*(J+2)+len(centers)**2))
    signatures=[[] for _ in centers]
    for _ in range(q):
        values=[F(0)]*(H+1)
        for j in range(J+1):
            h=2**j
            step=H//h
            wt=F(1,4*2**((J-j+1)//2))
            f=[F(3*i*i+rng.randrange(2),10*h*h) for i in range(h+1)]
            for i in range(H):
                k,t=divmod(i,step)
                values[i]+=wt*(f[k]+(f[k+1]-f[k])*t/step)
            values[H]+=wt*f[-1]
        assert all(2*b<=a+c for a,b,c in zip(values,values[1:],values[2:]))
        out=[(values[i-1]+values[i+1]-2*values[i])/4 for i in centers]
        assert sum(out)<=F(1,2*H)
        for sig,v in zip(signatures,out):sig.append(v)
    sep=min(max(abs(x-y) for x,y in zip(a,b)) for a,b in combinations(signatures,2))
    assert sep*H*H>F(1,10000)
    print('resolution cases tests scaled separation',H,len(centers),q,sep*H*H)
print('with replay',units*2)
