from learn702 import *
def brute(x,B,F,D,K,grid):
    obs={j:q for j,(path,q,n) in enumerate(K)}
    old=[o for o in grid if valid(o,B) and labels(o,obs)==labels(x,obs)]
    effects=set()
    for y in grid:
        if not valid(y,F) or labels(y,D)!=labels(x,D):continue
        d=frozenset(labels(x,obs)^labels(y,obs))
        n=min(sum(o[i]!=y[i] for i in x) for o in old)
        effects.add(((len({K[i][0] for i in d}),sum(K[i][2] for i in d),n),d))
    return {(c,d) for c,d in effects if not any(t!=c and all(i<=j for i,j in zip(t,c)) for t,s in effects)}
def test():
    rng=Random(7020)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for seed in range(120):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(4)}
        K=[(rng.randrange(2),(t(),t()),rng.randrange(1,4)) for j in range(9)]
        D={0:K[0][1]}
        a=Pair(x,B,F,D,K)
        ans=candidates(a)
        assert ans.keys()==brute(x,B,F,D,K,grid)
        tally['solve']+=1
        if not ans:continue
        free,rd,trace=learn(a,ans,Work())
        tally['solve']+=len(trace)
        tally['feasible']+=1
        tally['changed']+=min(ans)[0][1]>0
        tally['varied']+=bool(free)
        tally['refined']+=len(trace)>1
        for s in product([False,True],repeat=len(free)):
            z=x|dict(zip(sorted(free),s))
            assert ans.keys()==brute(z,B,F,D,K,grid)
            tally['images']+=1
            tally['pairsBound']+=1024
    print('tiny',dict(tally))
def negative():
    x=dict.fromkeys(range(1,11),False)
    B=set()
    F={(i,) for i in x}
    K=[(0,(i,TRUE),1) for i in x]
    a=Pair(x,B,F,{},K)
    ans=candidates(a)
    free,rd,trace=learn(a,ans,Work())
    assert not free
    print('rigid',trace)
    # Conditional forced charge hides an alternative when the antecedent changes.
    x={1:False,2:False}
    K=[(0,(i,TRUE),1) for i in x]
    F={(1,2)}
    a=Pair(x,set(),F,{},K)
    ans=candidates(a)
    assert len(ans)==2
    print('ties',learn(a,ans,Work())[-1])
    # Only omitted old pin needs to be restored to exclude a free final choice
    x={1:False,2:False}
    K=[(0,(1,TRUE),1),(0,(2,TRUE),2)]
    a=Pair(x,set(),F,{},K)
    ans=candidates(a)
    free,rd,trace=learn(a,ans,Work())
    assert not free and len(trace)==2
    print('refinement',trace)
if __name__=='__main__':test();negative()
