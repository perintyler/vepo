from triples import triples
from random import Random
rng=Random(275)
paths=count=0
for k in range(300):
    ps=[[j for j in range(-1,i) if j==i-1 or rng.random()<.47] for i in range(9)]
    m={(i,j):rng.randrange(8) for j,row in enumerate(ps) for i in row}
    w={e:rng.randrange(6) for e in m}
    rows,stats=triples(ps,m,w)
    visits={-1:[()]}
    for j,row in enumerate(ps):
        visits[j]=[p+(j,) for i in row for p in visits[i]]
    def value(p):
        es=list(zip((-1,)+p,p))
        times=[]
        for i,e in enumerate(es):
            times.append(w[e]+max((times[j] for j in range(i) if m[es[j]]&m[e]),default=0))
        return sum(w[e] for e in es),max(times),sum((m[e]&m[f]).bit_count() for i,e in enumerate(es) for f in es[:i])
    paths+=len(visits[8])
    assert paths<=2000000
    costs=set(map(value,visits[8]))
    front=sorted(x for x in costs if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in costs))
    assert [r[:3] for r in rows]==front and all(value(r.path)==r[:3] for r in rows)
    seeded,_=triples(ps,m,w,incumbents=visits[8][:3])
    assert [r[:3] for r in seeded]==front
    count+=len(rows)
print(paths,count)
