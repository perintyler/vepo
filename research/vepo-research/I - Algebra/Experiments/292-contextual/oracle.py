from contextual import selectors
from pooled import profiles,join,project
from itertools import product
from functools import cache
states=0
def feasible(rows,r,w,e):
    rows=tuple(rows)
    masks=[sum(1<<i for i,row in enumerate(rows) if row[j])
           for j in range(1,len(rows[0]))]
    good=sum(1<<i for i,row in enumerate(rows) if row[0])
    @cache
    def solve(s,r,w,e):
        global states
        assert states<1000000
        states+=1
        if not (s&good and s&~good):return True
        if not r:return False
        active=[m for m in masks if m&s and ~m&s]
        for b in range(1,1<<len(active)):
            c=b.bit_count()
            if c>w or (s&1 and c>e):continue
            parts=[s]
            for j,m in enumerate(active):
                if b>>j&1:parts=[a for x in parts for a in (x&m,x&~m) if a]
            if all(solve(x,r-1,w-c,e-c if x&1 else w-c) for x in parts):return True
        return False
    ok=solve((1<<len(rows))-1,r,w,e)
    solve.cache_clear()
    return ok
a,b,c=selectors(2)
for t in (a,b):
    data=tuple((x[0] and y[0],*x[1:],*y[1:]) for x,y in product(t,c))
    for r in (1,2,3):
        p=project(join(profiles(t,r),profiles(c,r)))
        for w in range(3,8):
            for e in range(2,w+1):
                actual=feasible(data,r,w,e)
                assert actual==any(u<=w and v<=e for u,v in p)
        print(len(data),r,p,states)
