from core706 import Solver,all_effects,ids
from learn702 import *
def truthset(x,B,F,D,K,grid):
    obs={j:q for j,(p,q,n) in enumerate(K)}
    old=[u for u in grid if valid(u,B) and labels(u,obs)==labels(x,obs)]
    pairs=set()
    for y in grid:
        if not valid(y,F) or labels(y,D)!=labels(x,D):continue
        d=labels(y,obs)^labels(x,obs)
        f=min(sum(u[i]!=y[i] for i in y) for u in old)
        pairs.add((frozenset(d),f))
    return {(d,f) for d,f in pairs if not any(v<=d and t<=f and (t<f or v!=d) for v,t in pairs)}
def tiny():
    rng=Random(7060)
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for _ in range(360):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(4)}
        K=[(rng.randrange(3),(t(),t()),rng.randrange(1,4)) for j in range(9)]
        D={0:K[0][1]}
        want=truthset(x,B,F,D,K,grid)
        ix=Solver(x,B,F,D,K)
        got={(frozenset(ids(m)),f) for m,f in all_effects(ix.root,Work())}
        assert got==want
        tally['cases']+=1
        tally['points']+=len(got)
        tally['nonminimal']+=sum(any(v<d for v,g in got) for d,f in got)
    print('tiny',dict(tally))
def controls():
    # x1 required. x2 or x3 and x4 required. Only x1,x2 observed.
    x=dict.fromkeys(range(1,5),False)
    K=[(0,(i,TRUE),1) for i in [1,2]]
    F={(1,),(2,3),(2,4)}
    old=Solver(x,set(),F,{},K)
    assert all_effects(old.root,Work())=={(1,1)}
    print("old aliases",(1,1))
    B={(-3,1),(-4,1)}
    ix=Solver(x,B,F|B,{},K)
    got=all_effects(ix.root,Work())
    assert got=={(1,3),(3,2)}
    print('chain',sorted(got))
    for n in [8,10]:
        x=dict.fromkeys(range(1,2*n+1),False)
        K=[(0,(i,TRUE),1) for i in x]
        F={(2*i+1,2*i+2) for i in range(n)}
        ix=Solver(x,set(),F,{},K)
        try:got=all_effects(ix.root,Work())
        except OverflowError as e:print('guard',n,str(e))
        else:print('independent',n,len(got))
if __name__=='__main__':controls()
