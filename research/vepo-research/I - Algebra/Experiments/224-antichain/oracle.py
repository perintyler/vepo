from antichain import Frontier
from itertools import permutations,product
from progress import _bits
from random import Random
def orders(n):
    for cells in product(range(3),repeat=n*(n-1)//2):
        ds=[1<<i for i in range(n)]
        it=iter(cells)
        for j in range(n):
            for i in range(j):
                v=next(it)
                if v==1:ds[j]|=1<<i
                if v==2:ds[i]|=1<<j
        if any(ds[i]&~ds[j] for j in range(n) for i in _bits(ds[j])):continue
        paths=[]
        for seq in permutations(range(n)):
            x=0
            for i in seq:
                x|=1<<i
                if ds[i]&~x:break
            else:paths.append(seq)
        yield ds,paths
def count(y):
    if not y:return 0
    p,*t=y
    return 1+count([u for u in t if u!=p])
def leq(x,y):
    return x[0]<=y[0] and all(not a&~b for a,b in zip(x[1],y[1]))
rng=Random(224)
cases=tests=total=0
capped=[]
for n in (3,4):
    allq=list(orders(n))
    panels=range(1,1<<7) if n==3 else [rng.randrange(1,1<<15) for _ in range(40)]
    for mask in panels:
        rows=[i+1 for i in _bits(mask)]
        d=[1<<i for i in range(n)]+[m|(1<<(n+i)) for i,m in enumerate(rows)]
        teams=[0]*n+[1]*len(rows)
        costs=[]
        for ds,paths in allq:
            # C = D. Two votes can always share exactly when their last-job
            # signatures across every linear extension coincide.
            signatures=[tuple(max(_bits(m),key=t.index) for t in paths) for m in rows]
            tests+=len(rows)*len(paths)
            order=tuple(ds+[(1<<(n+i)) | sum(1<<j for j in range(n) if ds[j] and any(ds[k]>>j&1 for k in _bits(m))) for i,m in enumerate(rows)])
            costs.append((count(signatures),order))
        expected={x for x in costs if not any(t!=x and leq(t,x) for t in costs)}
        try:f=Frontier(d,teams,range(len(d)),len(rows))
        except OverflowError:
            capped.append((n,mask))
            continue
        got={(s.price,s.order) for s in f.states}
        assert expected==got,(n,rows,expected-got,got-expected)
        cases+=1
        total+=len(got)
print(cases,tests,total,capped)
