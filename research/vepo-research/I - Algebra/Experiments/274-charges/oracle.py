from collections import Counter
from random import Random
from charges import prune,charge,residuals
from test_charges import stages
rng=Random(274)
n=paths=forced=survive=0
for k in range(257):
    m={(a,b):rng.randrange(16) for b in range(1,8) for a in range(b) if b==a+1 or rng.random()<.37}
    if k==256:m=stages([[5,10],[17,34],[20,40]])
    walks={0:[()]}
    for e in sorted(m):
        walks.setdefault(e[1],[]).extend(p+(e,) for p in walks[e[0]])
    allpaths=walks[max(walks)]
    paths+=len(allpaths)
    assert paths<=2000000
    costs={p:sum((m[a]&m[b]).bit_count() for i,a in enumerate(p) for b in p[:i]) for p in allpaths}
    best=min(costs.values())
    if k==256:assert best==1
    data={e:Counter(i for i in range(6) if z>>i&1) for e,z in m.items()}
    for base,labels in ((Counter(),data),residuals(data)):
        for reverse in (True,False):
            lb,bounds,path=charge(labels,base,reverse)
            assert lb<=best and tuple(zip(path,path[1:])) in costs
            for e,z in bounds.items():
                forced+=1
                assert z<=min(c for p,c in costs.items() if e in p)
    edges,upper,trace=prune(m)
    n+=len(m)
    survive+=len(edges)
    assert upper[0]>=best
    assert all(set(p)<=edges for p,c in costs.items() if c==best)
print(paths,forced,n,survive)
