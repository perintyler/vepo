from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, exp, expm1, log
from anonymous import plan, target_loads

if not __debug__: raise RuntimeError
used=Counter(reserve=10000)
def tick(kind="planner",k=1):
    if used.total()+k>200000: raise RuntimeError("aggregate cap")
    used[kind]+=k

grid=[p for p in product(range(7),repeat=3) if sum(p)==6]


@cache
def law(p,m):
    tick("law")
    result=Counter()
    for trace in product(range(3),repeat=m):
        tick("trace")
        mask,v=0,1
        for i in trace:
            mask |= 1<<i
            v*=p[i]
        result[mask]+=v
    assert sum(result.values())==6**m
    return result


@cache
def oracle(seen,m,w,r):
    tick("oracle")
    if not w or not m:
        return Q(comb(seen.bit_count(),r),comb(3,r))
    best=Q(0)
    for step in range(m+1):
        for p in grid:
            tick("option")
            v=sum(n*oracle(seen|s,m-step,w-1,r) for s,n in law(p,step).items())
            best=max(best,v/6**step)
    return best


for r,m,w in product(range(1,4),range(5),range(1,4)):
    assert plan(3,r,m,w,charge=tick).ratio==oracle(0,m,w,r)
print("grid",len(grid),45,used.total())
for h in (4,8):
    for w in (1,2,3):
        for r in (1,h//2,h):
            p=plan(h,r,h,w,charge=tick)
            print("equal budget",h,r,w,p.ratio,p.decisions[h,h,w])
for r in [8,1000,10**6,10**30,10**200]:
    for w in (1,2,3,4):
        tick("numeric",3*65)
        x,c=target_loads(r,w,.9)
        L=log(r)-log(-log(.9))
        assert abs(sum(x)-L)<1e-10
        assert all(abs(expm1(a)-b)<1e-10 for a,b in zip(x,x[1:]))
        assert abs(c-sum(a*exp(-sum(x[:j])) for j,a in enumerate(x)))<1e-10
        costs=[target_loads(r,w,exp(-exp(log(r)-L+step)))[1] for step in [1e-5,-1e-5]]
        slope=(costs[1]-costs[0])/2e-5
        delta=exp(-sum(x[:-1]))
        assert abs(slope-delta)<1e-7
        print("window",len(str(r)),w,round(c,7),round(delta,9))
print("before quantile",used.total())
for w in (1,2,3):
    lo,hi=7,40
    while hi-lo>1:
        b=(lo+hi)//2
        if plan(8,8,b,w,charge=tick).ratio>=Q(9,10):
            hi=b
        else:
            lo=b
    print("quantile",w,hi)
print(used,used.total())

