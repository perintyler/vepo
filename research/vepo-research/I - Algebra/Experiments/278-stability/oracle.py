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
for _ in range(160):
    s=dict(target=['a','b'],jobs=[[[i,rng.randrange(4),[c for c in 'ab' if rng.randrange(2)]]
            for i in range(-1,j) if i==j-1 or rng.random()<.5] for j in range(5)])
    f=front(s,{})
    r=Region(s,f[0])
    sample=rng.sample(list(r.prices),3)
    ranges={e:(max(0,r.prices[e]-rng.randrange(2)),r.prices[e]+rng.randrange(2)) for e in sample}
    outcomes=[front(s,dict(zip(sample,values))) for values in product(*(range(a,b+1) for a,b in ranges.values()))]
    expected=all(z[0]==f[0] for z in outcomes),all(z==f for z in outcomes)
    assert expected==r.stable(ranges)
    counts[expected]=counts.get(expected,0)+1
print(checks,counts)

def realize(n,edges):
    jobs=[]
    def add(row):
        jobs.append(row)
        return len(jobs)-1
    exit=[]
    opts=[]
    prior=[]
    for i in range(n):
        row=[[-1,4,[str(i)]]]+[[prior[j],1,[str((j,i))]] for j in range(i) if (j,i) in edges]
        a=add(row)
        b=add([[a,2,['shared']]])
        opts.append((a,b))
        prior.append(b)
        exit.append([b,4,[str(i)]])
    a=add([[-1,8,['a']]])
    exit.append([a,1,['b']])
    a=add([[-1,4,['c']]])
    b=add([[a,4,['d']]])
    exit.append([b,4,['e']])
    a=add(exit)
    target=sorted({f for row in jobs for _,_,xs in row for f in xs})
    add([[a,0,target]])
    return dict(jobs=jobs,target=target),opts
graphs=subsets=0
for n in range(1,5):
    universe=list(combinations(range(n),2))
    for flags in product((0,1),repeat=len(universe)):
        edges={e for e,k in zip(universe,flags) if k}
        graphs+=1
        s,opts=realize(n,edges)
        f=front(s,{})
        assert f[0]==[(9,8,2),(12,4,3)]
        r=Region(s,f[0])
        for bits in product((0,1),repeat=n):
            subsets+=1
            ok=not any(bits[i] and bits[j] for i,j in edges)
            selected=[e for i,e in enumerate(opts) if bits[i]]
            g=front(s,{e:1 for e in selected})
            assert (g[0]==f[0],g==f)==(ok,ok)==r.stable({e:(1,2) for e in selected})
print(graphs,subsets,checks)
