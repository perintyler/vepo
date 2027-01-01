from exchange786 import *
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
        layer=Layer(z,d,weights)
        for a,b in [(1,0),(2,3),(1,1)]:
            vals={x:(a*h+b*c,c) for x,(h,c) in zip(feasible,points)}
            for sign in [1,-1]:
                opt=min((v,sign*c) for v,c in vals.values())
                win=[x for x,(v,c) in vals.items() if (v,sign*c)==opt]
                pt,m,t,x,free,k=face(layer,a,b,sign,Budget())
                assert m==len(win) and x in win and t==sum(v==opt[0] for v,c in vals.values())
                assert free==set.union(*map(set,win))-set.intersection(*map(set,win))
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
    assert hull([(0,4),(1,2),(2,0)])==[(0,4),(2,0)]
    q=[(0,0)]
    for i in range(40):
        q=list(__import__('envelope783').product(q,[(0,(i+1)*2**i),(2**i,0)]))
    assert len(q)==41
    tally.update(trial(({1:False,2:False,3:False},set(),set(),{},[(0,(j,),j) for j in range(1,4)]),[{i:s[i-1] for i in range(1,4)} for s in product([False,True],repeat=3)],rng))
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
