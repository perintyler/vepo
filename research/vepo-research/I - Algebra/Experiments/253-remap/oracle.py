from conditional import frontier
from remap import compile_routes
from synclabel import synthesize
from cutcurve import check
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
    labels=synthesize(ps,w)[0]
    for t in targets if targets is not None else sorted({x for x,c,h in values}):
        opts={(c,h) for x,c,h in values if x==t}
        expected={z for z in opts if all(z==o or o[0]>z[0] or o[1]>z[1] for o in opts)}
        model=compile_routes(ps,w,weights,t,labels)
        paths2={-1:[()]}
        for j,row in enumerate(model.parents):paths2[j]=[p+(j,) for i in row for p in paths2[i]]
        accepted={p for p,v in zip(paths[len(ps)-1],values) if v[0]==t}
        actual=paths2[len(model.parents)-1]
        assert {model.lift(p) for p in accepted}==set(actual)
        assert {model.decode(p) for p in actual}==accepted
        f,stats=frontier(*model.args())
        assert {(s.work,s.span) for s in f}==expected
        assert all(evaluate(model.decode(s.path))==(t,s.work,s.span) for s in f)
        assert check(*model.args(),[s.path for s in f])[0] is None
        cases+=1
        moves+=stats[0]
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
