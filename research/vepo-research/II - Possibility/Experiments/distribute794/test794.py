from distribute794 import *
from lift_constraints import restrict
from order_blocks import Work
from repair_rules import valid
from attached_rules import TRUE
from random import Random
from test_source_effects import exhaustive
from itertools import product
def trial(args,grid,rng):
    allpairs=exhaustive(args,grid)
    expected={(d,f) for d,f in allpairs if not any(s==d and g<f for s,g in allpairs)}
    z=EffectSpectrum(*args)
    assert z.counts==Counter(d for x,d in expected)
    if expected:
        f=Group(z)
        for d in z.counts:
            win=[y for y,g in expected if g==d]
            m=len(args[-1])
            counts,need=f.gradient(d,m,Budget())
            assert counts==tuple(sum(j in y for y in win) for j in range(m))
            for signed in ([u for p,q,u in args[-1]],[j%7-3 for j in range(m)],[-1]*m):
                assert f.optimize(d,need,signed,Budget())==min(sum(signed[j] for j in y) for y in win)
    return Counter(grids=1,degrees=len(z.counts),effects=len(expected))
def tiny():
    rng=Random(718)
    V=range(1,5)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=4)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for _ in range(399):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(rng.randrange(5))}
        K=[(rng.randrange(3),(t(),t()),rng.randrange(1,4)) for j in range(8)]
        D={0:K[0][1]}
        tally.update(trial((x,B,F,D,K),grid,rng))
    args=({1:False},set(),set(),{},[(0,(1,TRUE),1)])
    assert restrict(frozenset({frozenset((-1,2))}),{2},Work())[1]==frozenset()
    tally.update(trial(args,[{1:False},{1:True}],rng))
    tally.update(trial(({1:False},set(),set(),{},[]),[{1:False},{1:True}],rng))
    base={(-1,2),(1,-2),(-3,4),(3,-4)}
    tally.update(trial((dict.fromkeys(V,False),base,base,{},[(0,(i,),1) for i in [1,1,-1,3,-3]]),grid,rng))
    c=Circuit(Budget())
    unit=CountEdge(0,0,0)
    a=c.plus(c.label(unit,-1),c.label(unit,1).moved(1))
    root=c.plus(c.times(a,c.label(unit,-2)),c.times(a,c.label(unit,2).moved(1)))
    counts=c.finish(root)
    f=Group(SimpleNamespace(visible={1,2},signs={0:1,1:2},on=set(),circuit=c,counts=counts))
    assert f.work['extracted']==1 and counts=={0:1,1:2,2:1}
    assert f.gradient(1,2,Budget())[0]==(1,1)
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
