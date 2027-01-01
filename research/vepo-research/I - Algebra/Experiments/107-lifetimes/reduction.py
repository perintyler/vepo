from lifetimes import History
from itertools import combinations
from collections import Counter
def build(m,sets):
    n=len(sets)
    B=n+1
    ranks=[0]*n
    values=[None]*n
    trace=[]
    pairs=[]
    def new(r,v):
        i=len(values)
        ranks.append(r);values.append(v)
        return i
    credits=[new(p,False) for p in range(m+2) for _ in range(B)]
    for t in range(m):
        p=m-t
        helpers=[]
        for i,s in enumerate(sets):
            if not s>>t&1:
                f=new(0,False);z=new(p+1,True)
                pairs.extend([(f,i),(f,z)])
                helpers.append(f)
        fillers=[new(p,True) for _ in range(B*(p+1)-sum(s>>t&1 for s in sets)+1)]
        trace.extend((i,) for i in fillers+fillers+helpers)
    trace.extend((i,) for i in list(range(n))+credits)
    baseline=len(set(trace))
    return History(ranks,pairs+[(i,) for i in range(len(ranks))],values,trace),baseline
C=Counter()
for m in range(1,4):
    for mask in range(1,1<<(1<<m)):
        sets=[i for i in range(1<<m) if mask>>i&1]
        best=next((j for j in range(1,len(sets)+1) if any(all(any(s>>t&1 for s in sub) for t in range(m)) for sub in combinations(sets,j))),None)
        if best is None:continue
        hist,base=build(m,sets)
        p=hist.optimum(work=C,limit=10000)
        assert sum(map(len,p))==best+base
        C.update(cases=1,turns=len(p),base=base,extra=best)
    print(C,flush=True)
