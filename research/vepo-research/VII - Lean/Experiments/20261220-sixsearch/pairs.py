from random import Random
from functools import cache
from itertools import product
from math import gcd,lcm
from fractions import Fraction as F
rng=Random(206)
bits=tuple(1<<i for i in range(6))
def subs(m):
    initial=m
    while m:
        yield m
        m=(m-1)&initial
@cache
def rows(mask,val):
    return tuple(tuple(t|s for s in (0,*subs(val))) for t in subs(63^mask) if t.bit_count()>=3)
def solve(leaves):
    piv={}
    for face in leaves:
        for row in rows(*face):
            r=dict.fromkeys(row,1)
            while r:
                k=min(r)
                if k not in piv:
                    piv[k]=r
                    break
                a,b=r[k],piv[k][k]
                r={j:w for j in r.keys()|piv[k].keys() if (w:=b*r.get(j,0)-a*piv[k].get(j,0))}
    v=[0]*64
    for k in range(63,0,-1):
        if k.bit_count()<3:continue
        if k in piv:
            v[k]=F(-sum(v[j]*w for j,w in piv[k].items()),piv[k][k])
        else:v[k]=rng.choice([-1,0,1])
    m=lcm(*(a.denominator for a in v))
    return [int(a*m) for a in v]
def fork(F,p):
    mask,val=F.pop(p)
    b=rng.choice([b for b in bits if not mask&b])
    F.extend([(mask|b,val),(mask|b,val|b)])
def shapes():
    deep=[(0,0)]
    for _ in range(4):
        fork(deep,-1)
        if rng.randrange(2):deep[-2:]=deep[-2:][::-1]
    for _ in range(rng.randrange(3)):
        fork(deep,rng.choice([j for j,(m,v) in enumerate(deep) if m.bit_count()<4]))
    shallow=[(0,0)]
    for _ in range(7):fork(shallow,0)
    return deep+shallow
def conflict(v):
    @cache
    def least(m,a,d):
        if all(not sum(v[j] for j in r) for r in rows(m,a)):return 1
        if not d:return 99
        return min(least(m|b,a,d-1)+least(m|b,a|b,d-1) for b in bits if not b&m)
    return least(0,0,3),least(0,0,4)
for k in range(6000):
    ps=shapes()
    v=solve(ps)
    a,b=conflict(v)
    if a>b:
        print(k,a,b,ps,[(i,c) for i,c in enumerate(v) if c])
        break
    if k%1000==999:print(k,flush=True)
