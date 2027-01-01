from quotient184 import *
rng=Random(18402)
pairs=0
for _ in range(128):
    dims=tuple(rng.choices([2,3],k=rng.randint(1,4)))
    nodes=list(bits((1<<rng.randrange(1,9))-1))
    rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.12)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.5} for j in nodes}
    g=Graph(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,len(nodes))),Work())
    z=Index(g)
    buckets=defaultdict(list)
    for x in product(*map(range,dims)):
        rec=direct(g,x)
        key=tuple(sorted((j,tuple(sorted(v.items()))) for j,v in rec.items()))
        buckets[key].append(x)
    assert len(buckets)==z.total
    for i,states in enumerate(sorted(buckets.values())):
        assert z.select(i)==states[0]
        for k,x in enumerate(states):
            assert z.encode(x)==(i,k) and z.decode(i,k)==x
            pairs+=1
print('checked',pairs)
