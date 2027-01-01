from itertools import combinations,product
from collections import Counter
from undo import History
from switch import Switch
C=Counter()
for n in range(6):
    possible=list(combinations(range(n),2))
    for bits in range(1<<len(possible)):
        edges=[e for i,e in enumerate(possible) if bits>>i&1]
        h=History(n,edges+edges[::2]+[(i,None) for i in range(n)]+[(None,i) for i in range(n)]+[(None,None)])
        z=Switch(h)
        d=z.routing.limit
        dense=z.routing.dense
        assert max(map(len,z.routing.outgoing),default=0)==d
        assert d==0 or sum(a in dense and b in dense for a,b in edges)>(d-1)*len(dense)
        best=min(max(Counter(a[b] for a,b in zip(edges,w)).values(),default=0) for w in product([0,1],repeat=len(edges)))
        assert best==d
        active=set(range(n))
        images={m:set(h.visible({i for i in range(n) if m>>i&1})) for m in range(1<<n)}
        def flip(i):
            old=images[sum(1<<j for j in active)]
            active.symmetric_difference_update([i])
            target=images[sum(1<<j for j in active)]
            prior=z.work.copy()
            out=z.flip(i)
            assert len(out)==len(old^target) and dict(out)=={j:j in target for j in old^target}
            assert z.work['push']-prior['push']<=d
            assert z.work['ready']-prior['ready']<=len(out)
        for m in range(1<<n):
            for i in list(active^{i for i in range(n) if m>>i&1}):flip(i)
            for i in range(n):flip(i);flip(i)
        C.update(graphs=1,orientations=1<<len(edges),transitions=n<<n)
print(C)
for edges in [[(0,i) for i in range(1,129)],list(combinations(range(32),2))]:
    z=Switch(History(max(b for a,b in edges)+1,edges))
    print(len(edges),z.routing.limit,len(z.flip(0)),z.work)
