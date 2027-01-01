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
from concessions import obstructions,minimal_sets
from test_concessions import threshold
from math import comb
rng=Random(279)
assignments=changed=tied=0
for _ in range(160):
    s=dict(target=['a','b'],jobs=[[[i,rng.randrange(4),[c for c in 'ab' if rng.randrange(2)]]
            for i in range(-1,j) if i==j-1 or rng.random()<.6] for j in range(4)])
    f=front(s,{})
    r=Region(s,f[0])
    dd,w,z,stats=obstructions(r)
    want=[set(),set()]
    for mask in range(1<<len(dd.jobs)):
        trial={e:r.prices[e]-1 for i,e in enumerate(dd.jobs) if mask>>i&1}
        g=front(s,trial)
        assignments+=1
        changed+=g[0]!=f[0]
        tied+=g[0]==f[0] and g!=f
        for k,(expected,root) in enumerate(zip((g[0]!=f[0],g!=f),(w,z))):
            assert dd.accepts(root,mask)==expected
            if expected:want[k].add(mask)
    for bad,root in zip(want,(w,z)):
        exact={p for p in bad if not any((p^(1<<i)) in bad for i in range(p.bit_length()) if p>>i&1)}
        assert exact==set(minimal_sets(dd,root)) and len(exact)==dd.size(dd.minima(root))
        assert dd.withhold(root).bit_count()==len(dd.jobs)-max(p.bit_count() for p in range(1<<len(dd.jobs)) if p not in bad)
print(checks,assignments,changed,tied)
for k in (4,8,16):
    dd,w,z,stats=obstructions(threshold(2*k,k))
    assert dd.size(dd.minima(z))==comb(2*k,k)
    print(2*k,len(dd.nodes),dd.size(dd.minima(z)),dd.withhold(z).bit_count())
