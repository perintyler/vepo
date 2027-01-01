from atlas import build
from random import Random
from itertools import product
from math import prod
rng=Random(277)
total=points=feasible=accepted=0
for case in range(160):
    jobs=[]
    routes={-1:[((),[])]}
    for j in range(7):
        row=[[u,rng.randrange(5),[c for c in 'abc' if rng.randrange(3)==0]]
             for u in range(-1,j) if rng.random()<.52 or u==j-1]
        jobs.append(row)
        routes[j]=[(p+(j,),cost+[(w,set(m))]) for i,w,m in row for p,cost in routes[i]]
    target=set('abc') if case%2 else {c for c in 'abc' if rng.randrange(2)}
    spec=dict(jobs=jobs,target=sorted(target))
    scores={}
    for p,arcs in routes[6]:
        total+=1
        assert total<=2000000
        if set.union(*(s for _,s in arcs))!=target:continue
        times=[]
        pairs=0
        for i,(w,z) in enumerate(arcs):
            times.append(w+max((times[k] for k,(_,s) in enumerate(arcs[:i]) if s&z),default=0))
            pairs+=sum(len(z&s) for _,s in arcs[:i])
        scores[p]=(sum(w for w,_ in arcs),max(times),pairs)
    front=sorted(x for x in set(scores.values()) if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in scores.values()))
    rows,pick=build(spec)
    assert [tuple(r['cost']) for r in rows]==front
    assert build(spec,rows)[0]==rows
    feasible+=bool(scores)
    points+=len(rows)
    for i,(r,x) in enumerate(zip(rows,front)):
        want={p for p,y in scores.items() if x==y}
        choices=[range(n) for a,b,n in r['choices']]
        assert r['routes']==prod(map(len,choices))==len(want)
        assert {tuple(pick(i,v)) for v in product(*choices)}==want
        accepted+=len(want)
print(total,feasible,points,accepted)
