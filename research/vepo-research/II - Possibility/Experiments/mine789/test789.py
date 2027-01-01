from mine789 import *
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
    count=0
    used=0
    if expected:
        w=Budget()
        rows,pay,flags=formula(*args,w)
        small,vis,fixed,expand=reduce_formula(rows,set(flags),w)
        cost=Counter(expand[i] for i in pay if i in expand)
        laws=rules(small,vis,z.signs,cost,args[-1],w)
        count=len(laws)
        for x,(saving,eq,_,_) in laws.items():
            for y,d in expected:
                assignment={s if j in y else -s for j,s in z.signs.items()}
                if set(x)<=assignment:
                    nxt=z._expand((assignment-set(x))|{-i for i in x})
                    assert (nxt,d) in expected
                    bill=lambda y:sum(args[-1][i][2] for i in y)
                    assert bill(y)-bill(nxt)==saving
                    if eq:
                        used+=1
                        assert sum(len(y^p)-len(nxt^p) for p,i in expected if i==d)>=0
    return Counter(laws=count,used=used,grids=1,degrees=len(z.counts),effects=len(expected))
#(grids=1,degrees=len(z.counts),effects=len(expected))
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
    h=lambda y:sum(sum(k for i,(a,b,k) in enumerate(zip(y,z,[2,1,1])) if a!=b) for z in ['101','011','110'])
    assert (h('101'),h('011'))==(5,6)
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
