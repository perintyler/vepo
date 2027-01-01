from locks713 import *
from tiny706 import truthset
from random import Random
from itertools import product
from types import SimpleNamespace
from attached_rules import TRUE
def tiny():
    rng=Random(7130)
    V=range(1,5)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=4)]
    def term():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for example in range(100):
        x=rng.choice(grid)
        B={(-i,j) for i in V if not x[i] for j in [rng.choice(list(V))]}
        F=B|{(term(),term()) for i in range(4)}
        K=[(rng.randrange(2),(term(),term()),rng.randrange(1,5)) for j in range(7)]
        D={0:K[0][1]}
        args=x,B,F,D,K
        fam=EffectFamily(*args)
        fail=Fail(fam)
        costs=truthset(*args,grid)
        bad=set()
        for mask in range(1<<len(K)):
            L=frozenset(i for i in range(len(K)) if mask>>i&1)
            possible={((len({K[i][0] for i in s}),sum(K[i][2] for i in s),f),s) for s,f in costs if not s&L}
            expected={(c,d) for c,d in possible if not any(t!=c and all(i<=j for i,j in zip(t,c)) for t,v in possible)}
            assert fail.check(L)==(not possible)
            q=Locked(L,fam,K)
            assert expected=={(c,q.select(c,k)) for c,n in q.counts.items() for k in range(n)}
            if not possible:bad.add(L)
        z,v=fail.blockers()
        want={L for L in bad if not any(L-{i} in bad for i in L)}
        assert want=={z.select(v,i)[0] for i in range(z.sizes[v[0]])}
        a,b=fail.successes(1,2)
        assert (128-len(bad))*b==128*a
        tally["no"]+=len(bad)
        tally["blocks"]+=len(want)
    print("tiny",dict(tally))
def dual(n,split):
    d=EffectDiagram()
    v=EMPTY
    for i in reversed(range(n)):
        pair=[i,n+i] if split else [2*i,2*i+1]
        v=d.choice(v,d.singleton(pair,2))
    f=Fail(SimpleNamespace(diagram=d,root=v))
    z,r=f.blockers()
    assert z.sizes[r[0]]==1<<n
    print("dual",n,split,len(f.live),len(z.reachable(r)),dict(z.work))
if __name__=='__main__':
    tiny()
    dual(10,False);dual(10,True);dual(60,False)
