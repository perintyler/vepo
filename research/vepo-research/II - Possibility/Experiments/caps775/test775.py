from caps775 import *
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
    for d,n in z.counts.items():
        truth=tuple(sum(j in x for x,t in expected if t==d) for j in range(len(args[-1])))
        feasible=[x for x,v in expected if v==d]
        loss={x:sum(len(x^y) for y in feasible) for x in feasible}
        weights=[n for _,_,n in args[-1]]
        points=[(loss[y],sum(weights[i] for i in y)) for y in feasible]
        cap=(min(b for h,b in points)+max(b for h,b in points))//2
        inc=min(h for h,b in points if b<=cap)
        if z.signs:
            j=min(z.signs)
            for yes in (False,True):
                sign=z.signs[j] if yes else -z.signs[j]
                choices=[p for p,y in zip(points,feasible) if (j in y)==yes and p[1]<=cap and p[0]<=inc]
                t=exact(z,d,truth,weights,cap,inc,3,5,Budget(),sign)
                if not choices:assert t is None
                else:
                    x,v,b,ties=t
                    assert (v,b)==min(choices) and (j in x)==yes
                    assert ties==choices.count((v,b))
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
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
