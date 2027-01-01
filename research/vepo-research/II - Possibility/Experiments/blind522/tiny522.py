from blind522 import *
from random import Random
from itertools import combinations
def brute(R,sz):
    tables=list(product(*map(range,sz)))
    return next(k for k in range(1,len(tables)+1) if any(all(any(covers(t,r) for t in T) for r in R) for T in combinations(tables,k)))
rng=Random(522)
def scalar(active,out,s):
    R={}
    for x in range(active+1):
        a=check(x,out)
        b=R.setdefault(x&s,a)
        R[x&s]=tuple(u&v for u,v in zip(a,b))
    return set(R.values())
for _ in range(200):
    n=rng.randint(1,7)
    active=(1<<n)-1
    s=rng.randrange(active+1)
    out=[]
    for j in range(rng.randint(1,4)):
        C=[(x,0) for x in range(1<<n) if rng.randrange(3)]
        F=[[rng.randint(-2,2) for _ in range(n+1)] for _ in range(rng.randint(2,3))]
        out.append((j,1,C,[0,*bits(active)],F))
    w=Work()
    assert set(patterns(planes(active,out,s,w),s,w))==scalar(active,out,s)
assert brute([(1,1),(2,3),(1,2)],[2,2])==3
assert brute([(1,3),(2,3),(3,1),(3,2)],[2,2])==2
active,out=data()
w=Work()
R=patterns(planes(active,out,S,w),S,w)
assert len(R)==20 and all(all(m.bit_count()==1 for m in r) for r in R)
print('200 exhaustive + strict trap + 20 singleton rows')
