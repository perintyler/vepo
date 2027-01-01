from depthroute import frontier
from ancestral import arcs
from itertools import product,combinations
from random import Random
cases=visits=pareto=moves=0
def test(ps,w,targets=None):
    global cases,visits,pareto,moves
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+(j,) for i in row for p in paths[i]]
    def evaluate(p):
        masks=[w[e] for e in arcs(p)]
        h=[]
        touched=0
        for i,x in enumerate(masks):
            h.append(1+max((h[j] for j,y in enumerate(masks[:i]) if x&y),default=0))
            touched|=x
        return touched,sum(x.bit_count() for x in masks),max(h,default=0)
    values=[evaluate(p) for p in paths[len(ps)-1]]
    visits+=len(values)
    assert visits<=1000000
    for t in targets if targets is not None else sorted({x for x,c,h in values}):
        opts={(c,h) for x,c,h in values if x==t}
        expected={z for z in opts if all(z==o or o[0]>z[0] or o[1]>z[1] for o in opts)}
        f,r,_,_=frontier(ps,w,t)
        assert {(s.cost,s.height) for s in f}==expected
        assert all(evaluate(s.path)==(t,s.cost,s.height) for s in f)
        moves+=r
        cases+=1
        pareto+=len(f)>1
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
