from flat import flat_suite
from collections import Counter
from itertools import product,combinations,count
from random import Random
rng=Random(870)
C=Counter()
def check(p,q,k):
    cursor=count()
    def build(p):return [((None if len(g)==1 else g[0]),[list(next(cursor) for i in range(d)) for d in (g if len(g)==1 else g[1:])]) for g in p]
    a,b=build(p),build(q)
    n=next(cursor)
    def emit(t,s):return [v for i,w in t for v in w[int(i in s)]]
    allm=[frozenset(i for i in range(k) if m>>i&1) for m in range(1<<k)]
    def part(suite):
        labels=list(range(n))
        for s in suite:
            x,y=emit(a,s),emit(b,s)
            if len(x)!=len(y):return None
            for i,j in zip(x,y):
                lo,hi=sorted((labels[i],labels[j]))
                if lo!=hi:labels=[lo if t==hi else t for t in labels]
        return labels
    opt=part(allm)
    suite=flat_suite(p,q,work=C).settings
    trial=flat_suite(p,q,randomize=True)
    assert part(trial.settings)==opt
    assert len(suite)<=1+sum(len(g)==3 for g in p+q)
    assert part(suite)==opt,(p,q,suite,opt,part(suite))
    C.update(cases=1,feasible=opt!=None,queries=len(suite),full=len(allm),needed=len(suite)>2)
    return len(suite)
S=[(1,)]+[(i,x,y) for i in range(2) for x,y in [(0,1),(1,0),(1,1)]]
plans=[list(row) for j in range(3) for row in product(S,repeat=j)]
for p,q in product(plans,repeat=2):check(p,q,2)
for _ in range(2500):
    k=rng.randint(1,5)
    p=[(rng.randrange(k),rng.randint(0,3),rng.randint(0,3)) for _ in range(rng.randint(1,8))]
    q=rng.sample(p,len(p))
    check(p,q,k)
print(C)
