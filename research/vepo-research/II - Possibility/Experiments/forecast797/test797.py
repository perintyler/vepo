from forecast797 import *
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
    if expected:
        for d in {i for y,i in expected}:
            for policy in policies:
                f=Group(z,policy)
                pred,w=forecast(f,d)
                c=f.index.circuit
                f.index.counts=c.finish(CountEdge(f.root.gate,f.root.shift,0))
                assert f.index.counts==Counter(k for y,k in expected)
                g=Budget()
                f.gradient(d,len(args[-1]),g)
                assert pred==[f.work['pairs'],g['block'],g['outside'],f.work['coefficients']]
    return Counter(grids=1,degrees=len({i for y,i in expected}),effects=len(expected))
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
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
