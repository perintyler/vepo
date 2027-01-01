from prune790 import *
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
    used=omitted=0
    if expected:
        c=Candidates(*args)
        prices=[p for _,_,p in args[-1]]
        for d,n in z.counts.items():
            allx={x for x,t in expected if t==d}
            kept=set()
            for y in allx:
                truth={s if j in y else -s for j,s in z.signs.items()}
                if not any(set(t)<=truth for t in c.banned):kept.add(y)
            assert c.counts[d]==len(kept)
            assert kept=={c.select(d,i,Budget()) for i in range(len(kept))}
            omitted+=n-len(kept)
            freq=[sum(j in x for x in allx) for j in range(len(prices))]
            q=CandidateLayer(c,d,prices,n,freq)
            pts={x:(sum(len(x^y) for y in allx),sum(prices[i] for i in x)) for x in allx}
            for b in range(max(b for h,b in pts.values())+1):
                used+=1
                best=min((pt for pt in pts.values() if pt[1]<=b),default=None)
                out,_=q.search(b,n*len(prices),1)
                if not best:assert out is None
                else:
                    assert out[:2]==best and out.count==sum(p==best for p in pts.values())
                    assert all(pts[x]==best for x in out.examples)
    return Counter(omitted=omitted,budgets=used,grids=1,degrees=len(z.counts),effects=len(expected))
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
