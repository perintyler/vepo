from fractions import Fraction as Q
from itertools import combinations
from math import prod,log
used=0
def reserve(c):
    global used
    assert used+c<=1600000
    used+=c

for n,tilt in ((8,Q(1,2)),(10,Q(1,2)),(10,Q(0))):
    k=2
    def f(x):
        matched=any(x>>j & x>>(j+4)&1 for j in range(4))
        return matched if n==8 else bool((matched or x&256) and x&512)
    y=list(map(f,range(1<<n)))
    gaps=[]
    for pair in combinations(range(4),k):
        prior=[Q(1,8)*(1-tilt if j in pair else 1) for j in range(8)]
        if n==10: prior.extend([Q(1,2),Q(31,32)])
        reserve((1<<n)*(1+n*(n-1)//2))
        den=prod(p.denominator for p in prior)
        mass=[prod(p.numerator if x>>i&1 else p.denominator-p.numerator for i,p in enumerate(prior)) for x in range(1<<n)]
        assert sum(mass)==den
        risks={}
        for U in combinations(range(n),k):
            u=sum(1<<i for i in U)
            risks[u]=Q(sum(mass[x] for x in range(1<<n) if y[x|u]!=y[x&~u]),den)
        opt=sum(16<<j for j in pair)
        for u in risks:
            if u==opt: continue
            t=(opt&~u).bit_count()
            gaps.append((risks[u]-risks[opt])*k/t)
    print(n,tilt,"minimum scaled gap",min(gaps),float(min(gaps)))
    assert min(gaps)>=tilt/13
    if not tilt: assert min(gaps)==0

for k in range(2,130):
    p=1/(4*k)
    for m in {2*k,k*k,k*(k+2)//2}:
        for tilt in (1/2,1/8,1/1024):
            reserve(k+1)
            q=p*(1-tilt)
            kl=k*(q*log(q/p)+(1-q)*log((1-q)/(1-p)))
            assert kl<=tilt**2/3
            best=(1-p*p)**(m-k)*(1-(1-q)**k)
            for r in range(1,k+1):
                flip=(1-p*p)**(m-k)*(1-(1-q)**(k-r)*(1-p)**r)
                assert (flip-best)*k/r>=45*tilt/256-1e-12
# No fair alternative. Omit a mandatory bit and k-1 hidden rights.
# Ambiguity is the event that the OR can be true.
k=64
m=2*k
p=1/(4*k)
q=p/2
opt=(31/32)*(1-p*p)**(m-k)*(1-(1-q)**k)
skip=1-(1-p*p)**(m-k)*(1-p*q)*(1-q)**(k-1)
print("without singleton",opt,skip)
print("units",used)

