from boundary181 import *
def trace(r,x,rows):
    out={}
    todo=r
    seen=0
    while todo:
        j=todo&-todo
        seen|=j
        vals={p:v[x[p]] for p,v in rows[j].items()}
        out[j]=vals
        todo=(todo|union(rec[1] for rec in vals.values()))&~seen
    return out
def control():
    valid=[(0,0,0),(1,0,0),(1,1,0),(1,1,1),(0,1,1)]
    rows={1:{0:((0,0),(1,0))},2:{0:((0,4),(1,0))},4:{1:((0,0),(1,0))}}
    def diff(x,y):return sum(j for j in (1,2) if trace(j,x,rows)!=trace(j,y,rows))
    assert all(diff(x,y) in (0,3) for x,y in combinations(valid,2) if sum(a!=b for a,b in zip(x,y))==1)
    assert diff(valid[0],valid[-1])==2
    print('restricted counterexample')
def run():
    rng=Random(18001)
    counts=Counter()
    for case in range(128):
        dims=tuple([2]*rng.randint(1,6))
        n=rng.randint(2,8)
        nodes=list(bits((1<<n)-1))
        roots=rng.sample(nodes,rng.randint(1,n))
        rows={j:{p:tuple((rng.randrange(2),sum(b for b in nodes if rng.random()<0.09)) for _ in range(d)) for p,d in enumerate(dims) if rng.random()<0.38} for j in nodes}
        states=list(product(*map(range,dims)))
        answers=[{r:trace(r,x,rows) for r in roots} for x in states]
        w=Work()
        g=Boundary(dims,states[0],rows,roots,w)
        g.build()
        g.verify()
        allpairs={sum(r for r in roots if a[r]!=b[r]) for a,b in combinations(answers,2)}
        assert set(reduced(allpairs,w))==set(g.keep)
        choices=[m for m in range(1<<n) if not m&~g.q and all(not k or m&k for k in allpairs)]
        best=min(map(int.bit_count,choices))
        ties=[m for m in choices if m.bit_count()==best]
        assert hit(g.keep,w)==(best,len(ties),min(ties))
        counts.update(states=len(states),pairs=comb(len(states),2),suites=1<<len(roots))
    print(counts)
control()
run()
