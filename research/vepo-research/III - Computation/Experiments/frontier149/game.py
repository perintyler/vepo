from itertools import combinations,permutations
from functools import cache
from collections import Counter
from random import Random
import sys
print(sys.version)
cost=Counter()
def charge(n=1):
    assert cost['choices']+n<2900000
    cost['choices']+=n
def canonical(paths):return tuple(sorted(set(p for p in paths if p)))
def reveal(paths,good,bad):
    out=[]
    for p in paths:
        v=[]
        for x in p:
            if x==bad:break
            if x not in good:v.append(x)
        if v:out.append(tuple(v))
    return canonical(out)
@cache
def game(paths):
    if not paths:return 0
    assert cost['states']<390000
    cost['states']+=1
    best=len(paths)
    for p in paths:
        worst=0
        for j,x in enumerate(p):
            charge()
            worst=max(worst,game(reveal(paths,p[:j],x)))
            if worst+1>=best:break
        else:
            if p[-1]>=0:
                charge()
                worst=max(worst,game(reveal(paths,p,None)))
        best=min(best,1+worst)
    return best
def check(paths,n):
    paths=canonical(paths)
    W=0
    for bad in range(1<<n):
        seen=set()
        charge(len(paths))
        for p in paths:
            for x in p:
                if x<0 or bad>>x&1:seen.add(x);break
        W=max(W,len(seen))
    assert game(paths)==W,(paths,W,game(paths))
    cost['checked']+=1
for pool in [[p for k in range(1,3) for p in permutations(range(3),k)],[p for k in range(1,4) for p in combinations(range(3),k)]]:
    for m in range(1<<len(pool)):check([p for i,p in enumerate(pool) if m>>i&1],3)
rng=Random(149)
for _ in range(400):
    check([tuple(sorted(rng.sample(range(5),rng.randrange(1,6))))+(-1-rng.randrange(2),) for _ in range(6)],5)
print(cost)
for mask in range(128):
    S={i for i in range(7) if mask>>i&1}
    exposed=S|{(i+1)%7 for i in S}
    needed={(i+j)%7 for i in S for j in (1,2,4)}
    assert len(needed-exposed)<=3
print('seven initial cells plus at most three further positions verified')
