from stairs import lower, combine, backward, certify
counts=[0]*6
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
    for t in targets if targets is not None else sorted({x for x,c,h in values}):
        opts={(c,h) for x,c,h in values if x==t}
        expected={z for z in opts if all(z==o or o[0]>z[0] or o[1]>z[1] for o in opts)}
        rev=backward(ps,w,weights)
        file,_=lower(ps,w,weights,t,jobs=False)
        job,_=lower(ps,w,weights,t)
        rfile,_=lower(*rev,t,jobs=False)
        rjob,_=lower(*rev,t)
        assert combine(job,file,max)==job and combine(rjob,rfile,max)==rjob
        joined=combine(job,rjob,max)
        relaxed={(c,h) for x,c,h in values if not x&~t}
        best={z for z in relaxed if all(z==o or o[0]>z[0] or o[1]>z[1] for o in relaxed)}
        for c,h in best:assert any(u<=c and v<=h for u,v in joined)
        witness=[p for p,(x,c,h) in zip(paths[len(ps)-1],values) if x==t and (c,h) in expected]
        assert (not certify(ps,w,weights,t,witness)[0])==(set(job)==expected)
        counts[0]+=set(file)==expected
        counts[1]+=set(job)==expected
        counts[2]+=set(joined)==expected
        counts[3]+=file!=job
        counts[4]+=set(job)!=best
        counts[5]+=set(joined)!=best
        cases+=1
for n in range(1,4):
    ps=[list(range(-1,j)) for j in range(n)]
    keys=[(i,j) for j,row in enumerate(ps) for i in row]
    for vals in product(range(4),repeat=len(keys)):test(ps,dict(zip(keys,vals)),range(4))
    print(n,cases,visits,counts,flush=True)
rng=Random(245)
for n in (5,8,12):
    for _ in range(200):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.4] for j in range(n)]
        w={(i,j):rng.randrange(16) for j,row in enumerate(ps) for i in row}
        test(ps,w)
    print(n,cases,visits,counts,flush=True)
