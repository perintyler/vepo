from test_splicing import build
from splicing import factor
from itertools import product
families=bad=visits2=0
def check_lang(routes,lang):
    global families,bad,visits2
    f=factor(*lang)
    assert set(routes)=={f.select(x) for x in product(*map(range,f.sizes))}
    assert len(routes)==f.nodes[f.root][0]
    must=set.intersection(*(set((-1,)+p) for p in routes))
    assert tuple(sorted(must))==f.mandatory
    cuts=[]
    for v,ids in f.states.items():
        d={}
        for p in routes:
            path=(-1,)+p
            if v in path:
                i=path.index(v)
                d.setdefault(path[i+1:],set()).add(path[:i])
        assert len({frozenset(x) for x in d.values()})==len(ids)
        if len(ids)==1 and v in must:cuts.append(v)
    assert sorted(cuts)==list(f.cuts)
    assert (f.unconstrained==len(routes))==all(len(x)==1 for x in f.states.values())
    families+=1
    bad+=f.unconstrained!=len(routes)
    visits2+=len(routes)
    assert visits2<=1000000
for n in range(1,5):
    words=[tuple(i for i in range(n-1) if b>>i&1)+(n-1,) for b in range(1<<(n-1))]
    for b in range(1,1<<len(words)):
        routes=[p for i,p in enumerate(words) if b>>i&1]
        check_lang(routes,build(routes))
print("subsets",families,bad,visits2,flush=True)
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
    check_lang([p for p,(x,c,h) in zip(paths[len(ps)-1],values) if (c,h) in best],(nodes,roots[:len(best)]))
    for root,(c,h) in zip(roots,caps):
        keep=[p for p,(x,y,z) in zip(paths[len(ps)-1],values) if y<=c and z<=h]
        if keep:check_lang(keep,(nodes,[root]))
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

print(families,bad,visits2)
