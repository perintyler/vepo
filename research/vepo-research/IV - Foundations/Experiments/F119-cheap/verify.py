from fractions import Fraction as F
from itertools import product
from random import Random
from math import log
from functools import cache
rng=Random(119)
used=0
def charge(n):
    global used
    assert used+n<=130000
    used+=n
def test(arcs,targets):
    n=len(arcs)
    charge(n*(1<<n))
    paths=[set()]
    depth=[0]
    for i,(p,d) in enumerate(arcs,1):
        paths.append(paths[p]|{i})
        depth.append(depth[p]+d)
    extra=[]
    assigned=set()
    for i in sorted(targets,key=depth.__getitem__):
        extra.append(sum(arcs[j-1][1] for j in paths[i]-assigned))
        assigned.update(paths[i])
    assert len(assigned)==n
    mass={}
    covered=0
    for bits in product((0,1),repeat=n):
        yes={i+1 for i,z in enumerate(bits) if z}
        prob=F(1)
        for z,(_,d) in zip(bits,arcs):
            p=F(1,4**d)
            prob*=p if z else 1-p
        hit=[i for i in targets if paths[i]<=yes]
        y=max((depth[i] for i in hit),default=0)
        mass[y]=mass.get(y,0)+prob
        covered+=prob*sum(arcs[j-1][1] for j in set().union(*(paths[i] for i in hit)))
    assert covered<=sum(F(d,4**d) for d in extra)
    for h in (-6,-2,-1,1,2,3,6):
        charge(len(mass)+len(extra))
        x=sum(F(2)**(d*h)*p for d,p in mass.items())
        y=F(1)
        for d in extra:
            y*=1+(F(2)**(d*h)-1)/4**d
        assert h*(y-x)>=0
    return mass,extra
for n in range(1,8):
    for k in range(30):
        a=[(rng.randrange(i+1),rng.randrange(4)) for i in range(n)]
        targets=set(range(1,n+1))-{p for p,d in a}
        targets.update(i for i in range(1,n+1) if rng.randrange(3)==0)
        test(a,targets)
print('transform tests',used)
print(test([(0,1),(1,1),(1,1)],{2,3}))
# Tick ln 4, price one tick. Target 1/16.
A=[(2,(48,16)),(3,(60,0,4)),(4,(48,12,4)),(5,(57,0,7)),(4,(36,28))]
@cache
def fail(c,t):
    if t<=0:return F(0)
    if c<2:return F(1)
    charge(5)
    return min(sum(w*fail(c-cost,t-j) for j,w in enumerate(p))/64
               for cost,p in A if cost<=c)
p=.125
I=(p*log(p/.25)+(1-p)*log((1-p)/.75))/2
for c in [16,32,64,128,256]:
    rate=-log(fail(c,c//16))/c
    print('rate',c,rate,'limit',I)
print('charged',used)
