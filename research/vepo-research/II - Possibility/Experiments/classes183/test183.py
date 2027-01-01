from classes183 import *
from savings182 import direct
def tiny():
    rng=Random(18301)
    count=0
    for i in range(128):
        dims=tuple(rng.choices([2,3],k=rng.randint(1,4)))
        n=rng.randrange(2,9)
        nodes=list(bits((1<<n)-1))
        rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.1)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.48} for j in nodes}
        g=Graph(dims,(0,)*len(dims),rows,rng.sample(nodes,rng.randint(1,n)),Work())
        K,*_=solve(g,g.q)
        D=Counter()
        for x in product(*map(range,dims)):
            count+=1
            obs=direct(g,x)
            key=tuple(sorted((j,tuple(sorted(v.items()))) for j,v in obs.items()))
            D[key]+=1
        assert K==Counter(D.values())
    print('tiny',count)
tiny()
