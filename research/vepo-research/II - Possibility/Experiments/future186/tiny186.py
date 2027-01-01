from future186 import *
rng=Random(18602)
count=0
diff=Counter()
for _ in range(128):
    n=rng.randint(1,8)
    a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.12])
    dims=(2,)*n+(1,)
    nodes=list(bits((1<<rng.randrange(2,10))-1))
    rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.18)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.28} for j in nodes}
    g=Graph(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,len(nodes))),Work())
    z=Future(g,a)
    c,proof,b=z.protocols()
    assert explicit(z)==c
    count+=z.states
    diff.update(proof.keys())
print('tiny',count,dict(diff))
