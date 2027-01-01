from itertools import combinations
from fractions import Fraction as Q
from math import prod
used=0
def reserve(c):
    global used
    assert used+c<=1400000
    used+=c

for n in range(2,6):
    E=list(combinations(range(n),2))
    hist={}
    for g in range(1<<len(E)):
        reserve((1<<n)*(2+n))
        nei=[0]*n
        for j,(u,v) in enumerate(E):
            if g>>j&1:
                nei[u]|=1<<v
                nei[v]|=1<<u
        d=max(x.bit_count() for x in range(1<<n) if
              len({a&x for a in nei})==1<<x.bit_count())
        hist[d]=hist.get(d,0)+1
        assert not d or max(map(int.bit_count,nei))>=1<<(d-1)
        f=[any(x>>i&1 and x&nei[i] for i in range(n)) for x in range(1<<n)]
        z=[0]*n
        for x,v in enumerate(f):
            w=prod((i+1 if x>>i&1 else 7-i) for i in range(n))
            crit=[i for i in range(n) if f[x^(1<<i)]!=v]
            if v:
                assert len(crit)<=2
            else:
                assert crit==[i for i in range(n) if x&nei[i]]
            for i in crit: z[i]+=w
        assert sum((i+1)*a for i,a in enumerate(z))<=2*8**(n+1)
    print(n,hist)
for m in range(1,10):
    reserve(m*(1<<m))
    pats=[sum(1<<j for j in range(m) if s>>j&1) for s in range(1<<m)]
    assert len(set(pats))==1<<m

eps=Q(1,64)
for m in range(2,6):
    reserve(m*(1<<(2*m))*(2*m+1))
    mask=(1<<m)-1
    def f(x):
        return bool((x&mask)&(x>>m))
    for s in range(m):
        risk=[Q(0)]*(2*m)
        for x in range(1<<(2*m)):
            # 1/4 uniform noise. On the non-noise component, fair side choice.
            mass=Q(1,4<<(2*m))
            if x<=mask:
                mass+=Q(3,8)*Q(1,1<<(m-1))*(Q(1,2)+( -8 if x>>s&1 else 8)*eps)
            if not x&mask: mass+=Q(3,8<<m)
            for i in range(2*m):
                if f(x)!=f(x^(1<<i)): risk[i]+=mass
        assert min(v for i,v in enumerate(risk) if i!=s+m)==risk[s+m]+3*eps
print("dependent matching gap",3*eps,"units",used)

