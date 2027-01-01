from cached675 import *
def tiny():
    rng=Random(671)
    V=set(range(1,6))
    states=[dict(zip(sorted(V),s)) for s in product([False,True],repeat=len(V))]
    def term():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    def row():return tuple(i*rng.choice([1,-1]) for i in rng.sample(sorted(V),2))
    def exact(x,F,D,K):
        options=defaultdict(set)
        for y in states:
            if not valid(y,F) or labels(x,D)!=labels(y,D):continue
            changed=[(p,n) for p,r,n in K if all(holds(x,t) for t in r)!=all(holds(y,t) for t in r)]
            z=frozenset(i for i in V if x[i]!=y[i])
            options[len({p for p,n in changed}),sum(n for p,n in changed),len(z)].add(z)
        return {c:s for c,s in options.items() if not any(d!=c and all(i<=j for i,j in zip(d,c)) for d in options)}
    total=0
    nontrivial=0
    for _ in range(220):
        x=rng.choice(states)
        F={row() for i in range(4)}
        D={j:(term(),term()) for j in range(2)}
        K=[(rng.randrange(4),(term(),term()),rng.randrange(1,16)) for i in range(7)]
        ix,R,G,trace=refine(x,set(),F,D,K,Work())
        ans=exact(x,F,D,K)
        assert ans==result(ix)
        for y in states:
            if valid(y,G):
                assert exact(y,F,D,K)==ans
                total+=1
                nontrivial+=bool(ans and y!=x and not valid(y,F))
    print("tiny",total,nontrivial)

tiny()
