from itertools import product
from math import comb
from fractions import Fraction as F
units=0
def tick(k):
    global units
    units+=k
    assert units<490000
# Two isolated symbols at the first menu, one each on the next two.
probe=((0,1,2,2),(0,0,1,0),(0,0,0,1))
prior=(F(1,6),F(1,6),F(1,3),F(1,3))
def support(mask):
    view=[tuple(p[x] for i,p in enumerate(probe) if mask>>i&1) for x in range(4)]
    return tuple(i for i,v in enumerate(view) if view.count(v)==1)
rows=[(j.bit_count(),sum(prior[x] for x in support(j)),F(len(support(j)),4)) for j in range(1,8)]
for t in range(1,6):
    best=[F(0)]*(3*t+1)
    for v in product(rows,repeat=t):
        tick(t)
        cost=sum(a for a,b,c in v)
        mass=F(1)
        for a,b,c in v:mass*=b
        best[cost]=max(best[cost],mass)
    assert all(best[b]==F(1,3**(2*t-b)) for b in range(t,2*t+1))
    print('menu',t,'min cost hard mass',best[t],'uniform',max(c for a,b,c in rows if a==1)**t)
# Binary three-stage verification. Given first probes x and k middle probes,
# the number u of missing middles determines the number of terminal guesses.
for num in range(1,10):
    z=F(num,9)
    value=max((2+z)/4,(1+z*z)/2)*z**3
    for t in range(1,6):
        best=F(0)
        for k in product(range(3),repeat=t):
            tick(t)
            nq=k.count(1)
            v=F(0)
            for j in range(nq+1):
                u=k.count(0)+j
                cost=t+sum(k)+u+t
                v+=F(comb(nq,j),2**nq)*z**cost*max(z,F(1,2))**u
                tick(1)
            best=max(best,v)
        assert best==value**t
    print('discount',z,'value',value)
print('units',units)
