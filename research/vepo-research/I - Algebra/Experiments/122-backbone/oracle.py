from itertools import combinations,product
from collections import Counter
from math import gcd
from undo import History
from waves import schedule
from eliminate import solve
from backbone import freedom
C=Counter()
for n in range(6):
    edges=list(combinations(range(n),2))
    for k in range(1<<len(edges)):
        atoms=[a for j,a in enumerate(edges) if k>>j&1]
        batch=schedule(History(n,atoms+atoms[::2]),range(n),[])
        for h in ((2,3) if n<=4 else (2,)):
            r=freedom(batch,h)
            old=solve(batch,h,menus=True)
            assert (r.cost,r.volume,r.menus)==(old.worst,old.volume,old.count)
            opt={x for x in product(range(h),repeat=n) if sum(2*w for a,b,w in batch.required if x[a]>=x[b])==r.cost}
            assert len(opt)==r.count and all(x in opt for x in product(*r.allowed))
            for scope,rows in r.bags:
                assert dict(rows)==Counter(tuple(x[v] for v in scope) for x in opt)
            assert {x for x in product(range(h),repeat=n) if all(tuple(x[v] for v in scope) in dict(rows) for scope,rows in r.bags)}==opt
            C.update(cases=1,dense=r.dense,local=r.local,menus=old.candidates,optima=r.count)
def marginal(s,ids):
    counts=Counter(tuple(x[i] for i in ids) for x in s)
    return tuple(sorted((p,n//gcd(n,len(s)),len(s)//gcd(n,len(s))) for p,n in counts.items()))
seen={}
pairs=list(combinations(range(4),2))
for weights in product(range(4),repeat=6):
    w={x:sum(t for (i,j),t in zip(pairs,weights) if x[i]<x[j]) for x in product(range(2),repeat=4)}
    opt=frozenset(x for x in w if w[x]==max(w.values()))
    key=tuple(marginal(opt,ij) for ij in pairs)
    assert seen.setdefault(key,opt)==opt
    C.update(marginals=1)
C.update(distinct=len(seen))
for n in range(2,10):
    def full(c):
        # source i, sink i, and second source and sink for negative term.
        # All auxiliaries take their unique best values independently.
        out=[]
        for v in product(range(2),repeat=n):
            score=sum(2 for i,j in combinations(range(n),2) if v[i]<v[j])
            score+=sum((c+1)*x+(2*i+1)*(1-x)+2 for i,x in enumerate(v))
            out.append((score,v))
        return {v for s,v in out if s==max(out)[0]}
    a,b=full(1),full(0)
    assert len(a)==n and b==a|{(0,)*n}
    for q in combinations(range(n),n-1):
        assert {tuple(v[i] for i in q) for v in a}=={tuple(v[i] for i in q) for v in b}
        C.update(obstruction=1)
print(C)
