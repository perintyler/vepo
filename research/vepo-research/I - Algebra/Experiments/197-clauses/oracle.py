from itertools import combinations,product,combinations_with_replacement
from functools import reduce
from operator import and_
from lanes import Registers
from progress import Ideals
count=maps=pairs=merges=0
for n in range(1,5):
    arcs=list(combinations(range(n),2))
    full=(1<<n)-1
    for e in range(1<<len(arcs)):
        d=[1<<i for i in range(n)]
        for k,(i,j) in enumerate(arcs):
            if e>>k&1:d[j]|=d[i]
        X=[s for s in range(1<<n) if all(not s>>j&1 or not d[j]&~s for j in range(n))]
        fs=[]
        for m in range(1<<(len(X)-1)):
            closed=[full]+[X[i] for i in range(len(X)-1) if m>>i&1]
            if all(x&y in closed for x in closed for y in closed):
                f=tuple(reduce(and_,(s for s in closed if x&~s==0)) for x in X)
                fs.append(f)
        maps+=len(fs)
        from clauses import factors
        for f in fs:
            y=factors(d,f)
            groups=[[x for x,z in zip(X,f) if z==t] for t in set(f)]
            free=0
            for g in groups:
                for s in g:free|=s^g[0]
            assert sum(y)==free
            for s in range(1<<n):
                pairs+=1
                assert pairs<=1000000
                cut=any(z&s and z&~s for z in y)
                ok=all(len({x&s for x in g})*len({x&~s for x in g})==len(g) for g in groups)
                assert cut!=ok,(d,f,y,s)
                merges+=ok
        count+=1
print(count,maps,pairs,merges)
