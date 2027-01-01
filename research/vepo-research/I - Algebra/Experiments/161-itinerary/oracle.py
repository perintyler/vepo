def bound(g):
    # Enumerate partial root matchings, permitting a survivor not to pair.
    src=dict(g.inputs);dst=dict(g.outputs)
    names=sorted(src,key=lambda p:p.startswith(b'b'))
    compat={p:[q for q in names if
                (p==q and src[p] is not Guard.PRESENT and not isinstance(dst[q],Original))
                or (p!=q and (src[p]==dst[q] or Original(p)==dst[q]))] for p in names}
    best=0
    succ={}
    def go(i):
        nonlocal best
        c['nodes']+=1
        if len(succ)+len(names)-i<=best:return
        if i==len(names):
            best=len(succ)
            return
        p=names[i]
        for q in compat[p]:
            if q in succ.values():continue
            r=q
            while r in succ:r=succ[r]
            if r==p and p!=q:continue
            succ[p]=q
            go(i+1)
            del succ[p]
        go(i+1)
    go(0)
    return 2*len(names)-best
from itertools import product,combinations_with_replacement, permutations
from collections import Counter
from random import Random
from guards import Guard,Original
from test_itinerary import instance
from itinerary import minimum
c=Counter()
for colors,limit in [(2,3),(3,2)]:
    pairs=list(product(range(colors),repeat=2))
    cases=[arcs for n in range(limit+1) for arcs in combinations_with_replacement(pairs,n)]
    for r,x in product(cases,repeat=2):
        p=instance(r,x)
        word=minimum(p)
        assert bound(p)==len(word.atoms),(r,x,word)
        c['cases']+=1;c['atoms']+=len(word.atoms)
    print(colors,c,flush=True)
rng=Random(161)
for i in range(50):
    edges=set(rng.sample(list(permutations(range(5),2)),rng.randrange(6)))
    if i%3==0:edges|={(0,1),(2,3)}
    if i%3==1:edges={(0,4),(4,1),(2,4),(4,3)}
    r=[(-1,0),(3,4),(7,-2)]
    x=[(2*v,2*v+1) for v in range(5)]+[(2*u+1,2*v) for u,v in edges]
    p=instance(r,x)
    good=((0,1) in edges and ((2,3) in edges or {(2,4),(4,3)}<=edges) or
          (2,3) in edges and {(0,4),(4,1)}<=edges)
    z=minimum(p)
    assert (len(z.trails)==1)==good,(edges,z)
    c['split',good]+=1
print(c)
