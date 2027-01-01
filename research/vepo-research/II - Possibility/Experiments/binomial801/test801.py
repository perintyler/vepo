from binomial801 import *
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
    z=Direct(*args)
    assert z.counts==Counter(d for x,d in expected)
    if expected:
        f=z.result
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
    assert not Direct({1:True},set(),{(1,),(-1,)},{},[]).counts
    for step in [0,3]:
        c=Proof(Budget())
        e=CountEdge(0,0,0)
        r=e
        for i in range(1,9):
            r=c.times(r,c.plus(c.label(e,-i),c.label(e,i).moved(step)))
        c.finish(r)
        f=Group(SimpleNamespace(visible=set(range(1,9)),signs={i:i+1 for i in range(8)},on=set(),circuit=c))
        assert f.work['grouped']==8
        for d,n in f.index.counts.items():
            freq,need=f.gradient(d,8,Budget())
            assert freq==(n//2 if not step else n*(d//step)//8,)*8
            assert f.optimize(d,need,list(range(-4,4)),Budget())==(-10 if not step else sum(range(-4,-4+d//step)))
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
