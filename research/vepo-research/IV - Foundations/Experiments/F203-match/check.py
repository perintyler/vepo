from itertools import combinations_with_replacement as combs, permutations
from functools import cache
from collections import defaultdict
ops=0
def step():
    global ops
    assert ops<480000
    ops+=1
@cache
def stab(edges):
    step()
    if not edges:return 0
    e=min(edges,key=int.bit_count)
    return 1+min(stab(tuple(v for v in edges if not v&b)) for b in (1<<i for i in range(e.bit_length()) if e>>i&1))
def cost(S):
    a=sorted(S)
    return stab(tuple(sorted({u^v for j,u in enumerate(a) for v in a[:j]})))
for n in (2,3,4):
    X=list(permutations(range(n)))
    W=[sum(1<<(i*n+j) for i,j in enumerate(p)) for p in X]
    maps=[[sum(((x>>p[j])&1)<<j for j in range(n)) for x in range(1<<n)] for p in X]
    best=n*n
    count=0
    for rows in combs(range(1<<n),n):
        if sum(x.bit_count() for x in rows)>=best:continue
        if any(tuple(sorted(m[x] for x in rows))<rows for m in maps):continue
        step()
        first=sum(r<<(i*n) for i,r in enumerate(rows))
        classes=defaultdict(list)
        for x in W:classes[x&first].append(x)
        count+=1
        b=first.bit_count()+max(map(cost,classes.values()))
        if b<best:
            best=b
            witness=rows
    print(n,best,witness,'plans examined',count,'states',ops,flush=True)
