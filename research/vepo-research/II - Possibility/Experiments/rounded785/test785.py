from rounded785 import *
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
        # Exact scalar minimization on each open interval of positive pair crossings.
        from fractions import Fraction
        slopes=sorted({Fraction(h-k,v-u) for h,u in points for k,v in points if u<v and h>k})
        intervals=[0]+slopes+[max(slopes,default=0)+1]
        ref=sorted({min((h+(s+t)*b/2,b,h) for h,b in points)[1:] for s,t in zip(intervals,intervals[1:])})
        for l,r,a in [(1,20,4),(1,2,1),(1,100000,1000)]:
            valid_pts=sorted({min((h+(s+t)*b/2,b,h) for h,b in points)[1:] for s,t in zip(intervals+[intervals[-1]],intervals[1:]+[r*n+1]) for s,t in [(max(s,Fraction(l*n,a)),min(t,Fraction(r*n,a)))] if s<t})
            assert between(Layer(z,d,weights),l,r,a,Budget(),[Budget(),Budget()],4)==valid_pts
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
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
