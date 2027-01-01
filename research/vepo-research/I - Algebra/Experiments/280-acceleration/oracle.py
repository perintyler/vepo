from itertools import product,combinations
from random import Random
from stability import Region
rng=Random(278)
checks=0
def front(s,durations):
    global checks
    paths={-1:[((),0,0,0,[],[])]}
    for j,row in enumerate(s['jobs']):
        paths[j]=[]
        for i,w,m in row:
            w=durations.get((i,j),w)
            z=set(m)
            for p,a,b,c,tags,times in paths[i]:
                end=w+max((t for x,t in zip(tags,times) if x&z),default=0)
                paths[j].append((p+(j,),a+w,max(b,end),c+sum(len(x&z) for x in tags),tags+[z],times+[end]))
    costs={p:(a,b,c) for p,a,b,c,tags,times in paths[j] if set().union(*tags)==set(s['target'])}
    checks+=len(paths[j])
    assert checks<=2000000
    points=sorted(x for x in set(costs.values()) if not any(y!=x and all(a<=b for a,b in zip(y,x)) for y in costs.values()))
    return points,{p:x for p,x in costs.items() if x in points}
counts={}
from acceleration import accelerate
rng=Random(280)
cases=assignments=nonzero=multi=0
for _ in range(300):
    jobs=[[[i,rng.randrange(5),[c for c in 'abc' if rng.randrange(2)]]
            for i in range(-1,j) if i==j-1 or rng.random()<.22] for j in range(6)]
    s=dict(target=['a','b','c'],jobs=jobs)
    pts,wins=front(s,{})
    if not wins:continue
    cases+=1
    multi+=len(wins)>1
    region=Region(s,pts)
    caps={e:min(2,x) for e,x in region.prices.items() if x}
    chosen,stats=accelerate(region,caps)
    answer=0
    common=sorted(set.intersection(*(set(zip((-1,)+p,p)) for p in wins))&set(caps))
    for amounts in product(*(range(1+caps[e]) for e in common)):
        discounts=dict(zip(common,amounts))
        work={e:region.prices[e]-n for e,n in discounts.items()}
        assignments+=1
        _,after=front(s,work)
        n=sum(amounts)
        expect={p:(a-n,b-n,c) for p,(a,b,c) in wins.items()}
        if expect==after:answer=max(answer,n)
        if all(x<=chosen.get(e,0) for e,x in discounts.items()):
            assert expect==after
    assert answer==sum(chosen.values())
    nonzero+=answer>0
print(cases,checks,assignments,nonzero,multi)
