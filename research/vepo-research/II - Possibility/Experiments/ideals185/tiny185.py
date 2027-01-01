from ideal185 import *
rng=Random(18502)
count=0
bad=0
for _ in range(128):
    n=rng.randint(1,8)
    a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.23])
    dims=(2,)*n+(1,)
    nodes=list(bits((1<<rng.randrange(1,8))-1))
    rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.18)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.36} for j in nodes}
    g=Graph(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,len(nodes))),Work())
    z=Legal(g,a)
    buckets=defaultdict(list)
    for x in product(*map(range,dims)):
        m=number(x)
        if any(a.pred[b]&~m for b in bits(m)):continue
        rec=direct(g,x)
        buckets[tuple(sorted((j,tuple(sorted(r.items()))) for j,r in rec.items()))].append(x)
    assert len(buckets)==z.total
    bad+=z.shortcut<z.total
    for i,states in enumerate(sorted(buckets.values())):
        assert z.select(i)==states[0]
        for k,x in enumerate(states):
            assert z.encode(x)==(i,k)
            assert z.decode(i,k)==x
            count+=1
print('tiny',count,bad)
