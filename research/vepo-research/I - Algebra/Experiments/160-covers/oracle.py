from itertools import permutations
from collections import Counter
from guards import Guard,Original
from covers import Network,partition
from mixed import minimum
c=Counter()
def bound(g):
    # Enumerate partial root matchings, permitting a survivor not to pair.
    src=dict(g.plan.inputs);dst=dict(g.plan.outputs)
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
for n in range(1,5):
    arcs=list(permutations(range(n),2))
    for mask in range(1<<len(arcs)):
        edges={e for i,e in enumerate(arcs) if mask>>i&1}
        g=Network(n,edges)
        paths=partition(n,g.arcs)
        length=1+min(sum(e not in edges for e in zip(p,p[1:])) for p in permutations(range(n)))
        assert len(paths)==length
        word=g.realize(paths)
        assert g.extract(word)==paths and len(word)==len(g.plan.roots)+length
        if n<=3:
            assert bound(g)==len(word)
            c['bounded']+=1
        if len(g.plan.roots)<=4:
            z=minimum(g.plan)
            assert len(z.atoms)==len(word)
            assert len(g.extract(z.atoms))==length
            c['full']+=1
        c['graphs']+=1;c['steps']+=len(word);c['paths']+=length
    print(n,c,flush=True)
