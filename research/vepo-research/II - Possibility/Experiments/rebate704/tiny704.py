from move703 import *
from archive704 import Archive,evaluate
def brute(a,opt,grid):
    old=[o for o in grid if valid(o,a.B) and labels(o,a.obs)==a.input]
    ans=set()
    for y in grid:
        if not valid(y,a.F) or labels(a.x,a.D)!=labels(y,a.D):continue
        delta=frozenset(labels(y,a.obs)^a.input)
        paths={a.K[j][0] for j in delta}
        dist=min(sum(u[i]!=y[i] for i in y) for u in old)
        ans.add((frozenset(paths),sum(a.K[j][2] for j in delta),dist,delta))
    for m in range(1<<len(opt)):
        paid={p for j,p in enumerate(sorted(opt)) if m>>j&1}
        costs={((len(paths-paid),b,f),d) for paths,b,f,d in ans}
        yield m,{(c,d) for c,d in costs if not any(t!=c and all(i<=j for i,j in zip(t,c)) for t,z in costs)}
def tiny():
    rng=Random(7041)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    counts=Counter()
    for _ in range(230):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(3)}
        K=[(rng.randrange(4),(t(),t()),rng.randrange(1,5)) for i in range(10)]
        D={0:K[0][1]}
        opt={i for i in range(4) if rng.randrange(3)}
        a=Pair(x,B,F,D,K)
        ix=Archive(x,B,F,D,K,set(),opt)
        eff=ix.effects()
        seen=set()
        counts['solve']+=2
        for m,expected in brute(a,opt,grid):
            assert evaluate(eff,m,ix.work)==expected
            counts['queried']+=1
            seen.update(d for c,d in expected)
            counts['ties']+=len(expected)>len({c for c,d in expected})
        assert seen=={d for c,d in eff}
        counts['extra']+=len(eff)>len(a.images())
    print("tiny",dict(counts))
def wide(n):
    x=dict.fromkeys(range(1,2*n+1),False)
    F={(2*i+1,2*i+2) for i in range(n)}
    K=[(i,(i,TRUE),1+(i%2)) for i in x]
    a=Archive(x,set(),F,{},K,set(),set(x))
    count=sum(z.count for z in a.plans.values())
    assert count==1<<n
    print('wide',n,len(a.plans),count,a.work['pareto'])
    if n<=9:assert len(a.effects())==count
    else:
        try:a.effects()
        except OverflowError:print('ties guard')
        else:raise AssertionError
if __name__=='__main__':tiny();wide(8);wide(10)
