from ideal import ideal_comparisons
from collections import Counter
from itertools import product,combinations,count
from random import Random
rng=Random(943)
C=Counter()
def check(p,q,k,deps):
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
    allm=[s for s in allm if all(i not in s or j in s for i,j in deps)]
    opt=part(allm)
    suite=ideal_comparisons(p,q,deps,work=C)
    assert set(suite)<=set(allm)
    assert len(suite)<=1+sum(len(g)==3 for g in p+q)
    assert part(suite)==opt,(p,q,suite,opt,part(suite))

    C.update(cases=1,feasible=opt!=None,queries=len(suite),full=len(allm),needed=len(suite)>2)
    return len(suite)
A=[(i,1-b,b) for b in range(2) for i in range(3)]
for m in range(8):
    deps=[e for j,e in enumerate(combinations(range(3),2)) if m>>j&1]
    for p,q in product(list(product(A,repeat=2)),repeat=2):check(p,q,3,deps)
print(C)
for _ in range(3800):
    k=rng.randint(1,6)
    p=[(rng.randrange(k),rng.randint(0,2),rng.randint(0,2)) for _ in range(rng.randint(1,9))]
    deps=[e for e in combinations(range(k),2) if rng.randrange(5)==0]
    check(p,rng.sample(p,len(p)),k,deps)
print(C)
