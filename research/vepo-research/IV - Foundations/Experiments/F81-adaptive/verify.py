from math import log, log1p, log2, expm1, ceil, floor
from collections import Counter
from random import Random

charged=0
def charge(n):
    global charged
    assert charged+n<=120000
    charged+=n

ln2=log(2)
def h(q):
    return (-q*log(q)-(1-q)*log1p(-q))/ln2

cases=Counter()
maxerr=0
for D in (8,9):
    L=2**D
    k=2.0**L
    a=D+log2(D)-10
    beta=a/k
    eta=a*L/(64*k**0.5)
    error=(1+beta)/(1-eta)
    for r in [1+1e-6,1.5,2,5,10,100,2**20,2**30]:
        t=a*L/(64*k*r)
        assert log1p(2**a/r)/ln2<=k*t
        for j in range(9):
            x=(a-beta)*j/8
            b=2**x
            time=log1p(b*expm1(ln2*beta)/(b+r))/ln2
            def gain(s):
                u=max(1,r*s)
                return log1p(b*(r-u)/(u*(r+b)))/ln2
            queries=[0.5,0.1,0.001]+[2.0**(-i) for i in range(2,610,5)]
            for pivot in (4*t/L,1/(k**0.5*r)):
                queries.extend(pivot*m for m in [0.1,0.99,1,1.01,10])
            charge(len(queries))
            for q in queries:
                w=h(q)
                G=q*gain(q)+(1-q)*gain(1-q)
                # near q=0 include a conservative majority bound if 1-q rounded to 1
                if q<1e-12:G=q*gain(q)+q/ln2
                rhs=time+error*max(0,w-t)
                assert G+beta*w<=rhs*(1+1e-12),(D,r,q,G,w,rhs)
                cases[1 if q<=4*t/L else 2 if q*r<=k**-0.5 else 3]+=1
print("local",sorted(cases.items()),charged,flush=True)
rng=Random(81)
for depth in range(2,8):
    for _ in range(10):
        leaves=range(1<<depth)
        charge(2*len(leaves))
        weights=[rng.randrange(1,100) for i in leaves]
        total=sum(weights)
        nodes=[]
        for level in range(depth):
            for prefix in range(1<<level):
                l=prefix<<(depth-level)
                m=l+(1<<(depth-level-1))
                r=m+(1<<(depth-level-1))
                mass=sum(weights[l:r])
                nodes.append((mass/total*h(sum(weights[l:m])/mass),l,m,r))
        nodes.sort(reverse=True)
        assert abs(sum(a[0] for a in nodes)-sum(w/total*log2(total/w) for w in weights))<1e-10
        values=Counter()
        for i in leaves:
            key=tuple(int(i>=m) if l<=i<r else rng.randrange(2) for w,l,m,r in nodes[:depth])
            values[key]+=weights[i]
        assert sum(w/total*log2(total/w) for w in values.values())+1e-10>=sum(a[0] for a in nodes[:depth])
print("tree",charged)
for L in (16,32,64,128,256,512):
    charge(1)
    k=2**L
    D=log2(L)
    d=ceil(log2(L*D))
    m=1<<d
    exits=floor(k/D)
    adaptive=d+log2(exits)+k-d-exits
    fixed=d+k*h(1/(m*exits))
    print("lanes",L,d,round(k*fixed/adaptive,6),round(D+log2(D),6),L,charged)

