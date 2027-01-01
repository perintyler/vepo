from itertools import product
from random import Random
from tieboxes import boxes,holes,le
def routes(nodes,r):
    if r==1:
        yield ()
    for e,c in nodes[r][1]:
        for p in routes(nodes,c):
            yield p+(e,)
points=list(product(range(2),repeat=3))
for present in product((0,1),repeat=8):
    ps=[p for p,b in zip(points,present) if b]
    unknown={x for x in points if not any(le(p,x) for p in ps)}
    assert holes(ps,(1,1,1))==sorted(x for x in unknown if not any(y!=x and le(x,y) for y in unknown))
rng=Random(276)
checks=queries=0
for _ in range(200):
    ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.4] for j in range(7)]
    m={(i,j):rng.randrange(8) for j,row in enumerate(ps) for i in row}
    w={e:rng.randrange(7) for e in m}
    paths={-1:[()]}
    for j,row in enumerate(ps):
        paths[j]=[p+((i,j),) for i in row for p in paths[i]]
    def compute(p):
        ts=[]
        for i,e in enumerate(p):
            ts.append(w[e]+max((ts[j] for j in range(i) if m[e]&m[p[j]]),default=0))
        return sum(w[e] for e in p),max(ts),sum((m[e]&m[f]).bit_count() for i,e in enumerate(p) for f in p[:i])
    costs={p:compute(p) for p in paths[6]}
    front={x for x in costs.values() if not any(x!=y and le(y,x) for y in costs.values())}
    caps=sorted(front)+holes(front,(60,60,100))+[tuple(rng.randrange(30) for i in range(3)) for j in range(10)]
    nodes,roots,_=boxes(ps,m,w,caps)
    for c,r in zip(caps,roots):
        queries+=1
        checks+=len(costs)
        assert checks<=2000000
        want={p for p,x in costs.items() if le(x,c)}
        assert nodes[r][0]==len(want) and set(routes(nodes,r))==want
print(queries,checks)
