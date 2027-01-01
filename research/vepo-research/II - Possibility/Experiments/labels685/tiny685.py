from labels685 import *
def brute(a,S,grid):
    pts=set()
    for u in grid:
        if not valid(u,a.B) or S&(labels(u,a.obs)^a.input):continue
        for v in grid:
            if not valid(v,a.F):continue
            diff=frozenset(S&(labels(v,a.obs)^a.input))
            if set(a.D)&diff:continue
            K=[a.K[j] for j in diff]
            c=len({p for p,r,n in K}),sum(n for p,r,n in K),sum(u[i]!=v[i] for i in u)
            pts.add((c,diff))
    return {(c,e) for c,e in pts if not any(c!=d and all(i<=j for i,j in zip(d,c)) for d,f in pts)}
if __name__=='__main__':
    rng=Random(685)
    V={1,2,3}
    grid=[dict(zip(sorted(V),s)) for s in product([False,True],repeat=3)]
    def lit():return rng.choice([1,2,3,-1,-2,-3])
    cases=queries=obligations=nontrivial=0
    for trial in range(90):
        x=rng.choice(grid)
        B={q for q in [(lit(),lit()) for _ in range(2)] if valid(x,[q])}
        F=B|{(lit(),lit()) for _ in range(3)}
        K=[(rng.randrange(2),(lit(),lit()),rng.randrange(1,8)) for _ in range(5)]
        D={0:K[0][1]}
        a=Pair(x,B,F,D,K)
        if not a.plans:continue
        t=Task(a,a.obs)
        assert brute(a,t.U,grid)==t.goal
        accepted=[]
        cuts=set()
        for bits in product([0,1],repeat=5):
            S={i for i,k in enumerate(bits) if k}
            ok=brute(a,S,grid)==t.goal
            if ok:accepted.append(S)
            assert not ok or t.seed<=S
            if t.seed<=S:
                bad=t.test(S)
                assert bool(bad)!=ok
                cuts.update(bad)
            queries+=1
        assert all(S&q for S in accepted for q in cuts)
        sol,C,w=optimize(t)
        assert sol in accepted and len(sol)==min(map(len,accepted))
        nontrivial+=len(sol)>len(t.seed)
        cases+=1
        obligations+=len(cuts)
    print("tiny",cases,queries,obligations,nontrivial)
