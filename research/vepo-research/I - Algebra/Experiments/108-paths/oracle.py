from paths import vertex_paths
from itertools import combinations
from collections import Counter
from random import Random
C=Counter()
def check(graph,compile=True):
    case=vertex_paths(graph)
    verts=sorted(set().union(*graph))
    optimum=next(k for k in range(len(verts)+1) if any(all(set(e)&set(s) for e in graph) for s in combinations(verts,k)))
    if compile:
        idx=case.index()
        assert idx.edges==case.edges,(graph,idx.edges[:10],case.edges[:10])
        monitor=idx.monitor(case.tokens)
        C.update(compiled=1)
    touched=case.incidence()
    assert max(map(len,touched))<=2
    raw=list(case.tokens)
    for i in case.writes:
        if raw[i]:C['mutations']+=1
        raw[i]=0
        C.update(test_resets=len(touched[i]))
        for j in touched[i]:
            a,b,r=case.edges[j]
            assert raw[a]==raw[b]
        if compile:
            got=monitor.replace(i,0)
            rank=next((r for a,b,r in case.edges if raw[a]!=raw[b]),None)
            assert got==(idx.probes[rank] if rank!=None else None)
    assert not any(raw)
    g=case.history()
    p=g.optimum(work=C,limit=10000)
    assert sum(map(len,p))==case.baseline()+optimum,(graph,case.baseline(),optimum)
    C.update(cases=1,edges=len(graph),writes=len(case.writes),base=case.baseline(),extra=optimum)
for n in range(2,5):
    E=list(combinations(range(n),2))
    for m in range(1,1<<len(E)):
        check([e for j,e in enumerate(E) if m>>j&1])
    print(C,flush=True)
rng=Random(108)
for n in range(5,9):
    for j in range(4):
        E=list(combinations(range(n),2))
        rng.shuffle(E)
        deg=Counter()
        graph=[]
        for a,b in E:
            if max(deg[a],deg[b])<3 and rng.random()<.65:
                graph.append((a,b));deg.update([a,b])
        if graph:check(graph,j==0)
    print(C,flush=True)
