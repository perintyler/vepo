from itertools import combinations,product,combinations_with_replacement
from functools import reduce
from operator import and_
from lanes import Registers
from progress import Ideals
count=maps=pairs=merges=0
for n in range(1,4):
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
        least=len(X)
        for a,b in combinations_with_replacement(fs,2):
            pairs+=1
            if len(set(zip(a,b)))==len(X):
                least=min(least,max(len(set(a)),len(set(b))))
        bound,mask=min((max(Ideals(d,s).size,Ideals(d,s^full).size),s) for s in range(1<<n))
        assert least==bound
        z=Registers(d,full,[mask,full^mask])
        for x,y in product(X,repeat=2):
            assert z.merge(z.encode(x),z.encode(y))==z.encode(x|y)
            merges+=1
        count+=1
print(count,maps,pairs,merges)
