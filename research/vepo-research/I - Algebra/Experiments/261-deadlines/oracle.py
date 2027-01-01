from deadlines import compile_caps,frequency
from collections import Counter
from ancestral import arcs
from itertools import product,combinations
from random import Random
weight_rng=Random(246)
cases=visits=pareto=moves=0
def test(ps,w,targets=None):
    global cases,visits,pareto,moves
    weights={e:weight_rng.randrange(9) for e in w}
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+(j,) for i in row for p in paths[i]]
    def evaluate(p):
        masks=[w[e] for e in arcs(p)]
        h=[]
        touched=0
        for i,x in enumerate(masks):
            h.append(weights[list(arcs(p))[i]]+max((h[j] for j,y in enumerate(masks[:i]) if x&y),default=0))
            touched|=x
        return touched,sum(weights[e] for e in arcs(p)),max(h,default=0)
    values=[evaluate(p) for p in paths[len(ps)-1]]
    visits+=len(values)
    assert visits<=1000000
    opts={(c,h) for x,c,h in values}
    best=sorted(z for z in opts if all(z==o or o[0]>z[0] or o[1]>z[1] for o in opts))
    mid=sorted(opts)[len(opts)//2]
    caps=best+[mid,(mid[0]-1,mid[1]-1),(max(c for c,h in opts),max(h for c,h in opts))]
    nodes,roots,stats=compile_caps(ps,w,weights,caps)
    for root,(c,h) in zip(roots,caps):
        keep=[p for p,(x,y,z) in zip(paths[len(ps)-1],values) if y<=c and z<=h]
        assert frequency(nodes,root)==(len(keep),Counter(e for p in keep for e in arcs(p)))
        cases+=1
    moves+=stats[1]
    pareto+=sum(sum((y,z)==pair for x,y,z in values)>1 for pair in best)
for n in range(1,4):
    ps=[list(range(-1,j)) for j in range(n)]
    keys=[(i,j) for j,row in enumerate(ps) for i in row]
    for vals in product(range(4),repeat=len(keys)):test(ps,dict(zip(keys,vals)),range(4))
    print(n,cases,visits,pareto,moves,flush=True)
rng=Random(245)
for n in (5,8,12):
    for _ in range(200):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.4] for j in range(n)]
        w={(i,j):rng.randrange(16) for j,row in enumerate(ps) for i in row}
        test(ps,w)
    print(n,cases,visits,pareto,moves,flush=True)
