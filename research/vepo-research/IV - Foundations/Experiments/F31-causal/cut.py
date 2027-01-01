"""Charging policy comparisons, occupancy transitions, and continuous instances."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import cache
from math import exp,expm1,isclose
from random import Random

if not __debug__: raise RuntimeError
charge=Counter(reserve=5000)
def tick(key):
    if charge.total()>=140000: raise RuntimeError("aggregate")
    charge[key]+=1

A=range(1,16)
@cache
def draw(mask,n):
    p={15:F(1)}
    for _ in range(n):
        q=defaultdict(F)
        for r,pr in p.items():
            for a in (1,2,4,8):
                if a&mask:
                    tick("transition")
                    q[r&~a]+=pr/mask.bit_count()
        p=q
    assert sum(p.values())==1
    return p

def solve(n1,n2,n3):
    start=draw(15,n1)
    last={}
    for r in range(16):
        last[r]={}
        for b in A:
            tick("last")
            last[r][b]=sum((p for z,p in draw(b,n3).items() if not z&r),F())
    peak={r:max(v.values()) for r,v in last.items()}
    def value(m,a,b):
        tick("option")
        return sum(p*(peak[m&r] if not b else last[m&r][b]) for r,p in draw(a,n2).items())
    tab={(m,a,b):value(m,a,b) for m in start for a in A for b in range(16)}
    vals=[]
    for early,late in [(False,False),(True,False),(False,True),(True,True)]:
        opts=[(a,b) for a in A for b in ([0] if late else A)]
        if early:
            vals.append(sum(p*max(tab[m,a,b] for a,b in opts) for m,p in start.items()))
        else:
            vals.append(max(sum(p*tab[m,a,b] for m,p in start.items()) for a,b in opts))
        for m in start:
            for o in opts:
                tick("comparison")
    none,left,right,both=vals
    assert none<=min(left,right)<=max(left,right)<=both
    print((n1,n2,n3),*vals)
    return (left>right)-(left<right)

print("lengths none early late both")
signs=set(solve(*triple) for triple in [(1,1,3),(2,2,2),(4,2,2),(4,1,3),(5,2,1),(2,1,4)])
print("direction",sorted(signs))
assert signs!={0}

rng=Random(31)
for w in range(2,6):
    for j in range(1000):
        tick("instance")
        x=[rng.uniform(.05,.4)]
        for _ in range(w-1):
            x.append(expm1(x[-1]))
        optimal=cost=excess=noise=0.
        s=u=64.
        for i,v in enumerate(x):
            optimal+=s*v
            s*=exp(-v)
            # Four equal populations with independent rates and arbitrary wasted work.
            rates=[v*rng.uniform(0,2) for _ in range(4)] if j else [v]*4
            waste=rng.random() if j else 0
            cost+=waste+u*sum(rates)/4
            excess+=waste+u*sum(expm1(v-y)+y-v for y in rates)/4
            mu=u*sum(exp(-y) for y in rates)/4
            u=min(u,mu*rng.uniform(.95,1.05)) if i<w-1 and j else mu
            noise+=exp(v)*(u-mu)
        assert excess>=-1e-10
        assert isclose(cost-optimal,excess+noise+exp(x[-1])*(s-u),abs_tol=1e-10)
print(charge,charge.total())

