from factor714 import *
from random import Random
def case(prices):
    z=EffectDiagram()
    v=EMPTY
    for support,c in prices.items():
        v=z._apply('min',v,z.singleton(support,c),EMPTY,0)
    out=factor(z,v,Work())
    blocks=[{z.nodes[i][0] for i in z.reachable((n,0))} for n in out]
    scope=sorted(set().union(*prices))
    for m in range(1<<len(scope)):
        part={j for i,j in enumerate(scope) if m>>i&1}
        a,b={},{}
        for support,c in prices.items():
            l=support&part
            r=support-part
            a[l]=min(a.get(l,c),c)
            b[r]=min(b.get(r,c),c)
        ok=len(a)*len(b)==len(prices) and all(c+v[1]==a[s&part]+b[s-part] for s,c in prices.items())
        assert ok==all(not (p&part and p-part) for p in blocks)
    return len(out),1<<len(scope)
def random_cases():
    rng=Random(714)
    total=0
    for _ in range(260):
        data={frozenset(i for i in range(6) if rng.randrange(2)):rng.randrange(9) for j in range(rng.randrange(1,30))}
        n,k=case(data)
        total+=k
    print("tiny",total)
    # Same unweighted relation, two incompatible fee patterns
    for coupled in (False,True):
        fees={frozenset([a,b]):a+b+int(coupled and a==0 and b==2) for a in [0,1] for b in [2,3]}
        result,k=case(fees)
        assert result==2-int(coupled)
        print("coupled",coupled,result)
def wide():
    z=EffectDiagram()
    v=UNIT
    for i in reversed(range(100)):
        p=z.choice(z.singleton([i*2],1),z.singleton([i*2+1],2))
        v=z.product(v,p)
    w=Work()
    out=factor(z,v,w)
    assert len(out)==100
    print("wide",len(out),z.sizes[v[0]],dict(w),dict(z.work))
if __name__=='__main__':random_cases();wide()
