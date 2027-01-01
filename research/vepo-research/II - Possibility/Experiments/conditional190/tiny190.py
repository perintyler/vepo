from conditional190 import *
rng=Random(19001)
total=Counter()
for _ in range(128):
    n=rng.randint(1,7)
    a=Groups(list(range(n)),[(-i,j) for i in range(1,n+1) for j in range(1,i) if rng.random()<0.19])
    states=[m for m in range(1<<n) if all(not a.pred[b]&~m for b in bits(m))]
    q=rng.randint(1,7)
    def query():
        j,k,h=rng.choices(list(a.pred),k=3)
        return {x:(x&j,x&(k if x&j else h)) for x in states}
    qs=[query() for _ in range(q)]
    E={b:sum(1<<i for i,z in enumerate(qs) if any(z[x]!=z[x^b] for x in states if x&b and not x&a.succ[b])) for b in a.pred}
    sampler=Tags(a,(1<<q)-1,E,Work())
    for x in (0,a.universe):
        K={b:sum(1<<i for i,z in enumerate(qs) if all(z[x]!=z[y] for y in states if b&(x^y))) for b in E}
        best=0
        for m in range(1<<q):
            possible=[y for y in states if all(qs[i][x]==qs[i][y] for i in range(q) if m>>i&1)]
            active=sum(b for b in E if E[b]&m)
            free=sum(b for b in E if E[b]&m and not K[b]&m)
            exact=len({y&active for y in possible})
            assert exact==sampler.count(free)
            best=max(best,exact)
            total["batches"]+=1
        assert sampler.best(K)[0]==best
    total["states"]+=len(states)
print(dict(total))
