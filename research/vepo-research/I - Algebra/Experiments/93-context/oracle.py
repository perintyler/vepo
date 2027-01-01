from context import ideal_suite,context_suite,contextual,Copy
from itertools import product,combinations,count
from collections import Counter
from random import Random
rng=Random(935)
C=Counter()
def subsets(xs):
    return [frozenset(x for i,x in enumerate(xs) if m>>i&1) for m in range(1<<len(xs))]
def pairs(F):
    return {(i,j,i in m,j in m) for m in F for i in range(3) for j in range(3)}
def obligations(F):
    V={frozenset(F)}|{frozenset(s for s in F if (i in s)==b) for i in range(3) for b in (0,1)}
    needed={a&b for a in V for b in V}
    for a in V:
        subs={b for b in V if b and b<a}
        for pack in subsets(tuple(subs)):
            if sum(map(len,pack))==len(frozenset().union(*pack)):
                needed.add(a.difference(*pack))
    return needed-{frozenset()}
cube=subsets(range(3))
for F in subsets(cube):
    needed=obligations(F)
    test=context_suite(range(3),F)
    assert len(test)<=7 and all(x.intersection(test) for x in needed)
    for S in subsets(tuple(F)):
        ok=all(r&S for r in needed)
        cover=pairs(F)==pairs(S)
        if frozenset() in F and frozenset(range(3)) in F:assert cover==ok
        assert cover or not ok
        C.update(contexts=1,residuals=cover and not ok)
print(C)
def emit(plan,mask,data):
    it=iter(data)
    out=[]
    for g in plan:
        for b,w in enumerate(g if len(g)==1 else g[1:]):
            seg=[next(it) for _ in range(w)]
            if len(g)==1 or b==(g[0] in mask):out.extend(seg)
    return out
def check(p,q,F,S):
    z=contextual(p,q,S)
    valid=True
    colored={}
    for m in F:
        a,b=emit(p,m,count()),emit(q,m,count())
        if len(a)!=len(b):valid=False;break
        if any(colored.setdefault(y,x)!=x for x,y in zip(a,b)):valid=False;break
    assert valid==isinstance(z,Copy),(p,q,F,S,z)
    if valid:
        values=z.apply(tuple(range(z.size)),-1)
        assert all(emit(p,s,count())==emit(q,s,values) for s in F)
    elif z.slot is None:
        x=z.settings[0]
        assert x in F and len(emit(p,x,count()))!=len(emit(q,x,count()))
    else:
        x,y=z.settings
        a,b=emit(p,y,count()),emit(q,y,count())
        slot=b[a.index(z.slot)]
        assert emit(p,x,count())[emit(q,x,count()).index(slot)]!=z.slot
    C.update(trials=1,success=valid)
G=list(combinations(range(3),2))
atoms=[(1,)]+[(i,1-b,b) for i in range(3) for b in range(2)]
P=list(product(atoms,repeat=2))
for deps in subsets(G):
    F=[m for m in cube if all(i not in m or j in m for i,j in deps)]
    S=ideal_suite(range(3),deps)
    for p,q in product(P,repeat=2):check(p,q,F,S)
    # Exact optimum when the two extremes are required
    E={frozenset(),frozenset(range(3))}
    def embeds(rows):
        return all((not any(j in s and i not in s for s in rows))==
                   (not any(j in s and i not in s for s in F))
                   for i,j in product(range(3),repeat=2))
    T=subsets(list(set(F)-E))
    h=min(len(U) for U in T if pairs(F)==pairs(U|E))
    assert h==min(len(U) for U in T if embeds(U))
    C['posets']+=1
for _ in range(3000):
    F=rng.sample(cube,rng.randint(0,8))
    S=context_suite(range(3),F)
    p=[(rng.randrange(3),rng.randint(0,4),rng.randint(0,4)) for _ in range(7)]
    check(p,rng.sample(p,len(p)),F,S)
print(C)
