from clip743 import Clip
from series739 import Series,Reform,order,mult,plus,quotient,precision
from sweep727 import Prop,Work,TRUE,valid,restrict
from collections import Counter
def query(ix,y,n,T):
    if ix.bad:return None
    seq=order(ix)[0]
    z=Clip(seq)
    precision(1)
    t=z.finish(z.prepare(ix,seq,T,y,n))
    return t if t and t[0]<=T else None
from random import Random
from test_source_effects import exhaustive
from itertools import product
def trial(args,grid,rng):
    allpairs=exhaustive(args,grid)
    expected={(d,f) for d,f in allpairs if not any(s==d and g<f for s,g in allpairs)}
    ix=Reform(args)
    for d,f in expected:
        assert query(ix,d,set(range(len(args[-1])))-d,f)==(f,1,0)
    ids=list(range(len(args[-1])))
    tally=Counter(cases=1,effects=len(expected))
    for k in range(10):
        yes={i for i in ids if k and rng.randrange(6)==0}
        no={i for i in ids if k and rng.randrange(5)==0}
        feasible={(d,f) for d,f in expected if yes<=d and not no&d}
        goal=None
        if feasible:
            best=min(f for d,f in feasible)
            goal=(best,)+tuple(sum(f==best+j for d,f in feasible) for j in range(2))
        assert query(ix,yes,no,best+1 if feasible else 4)==goal
        if feasible:
            assert query(ix,yes,no,best-1) is None
            assert query(ix,yes,no,best)[:2]==goal[:2]
        tally["masks"]+=1
        tally["feasible"]+=int(bool(feasible))
    return tally
def tiny():
    p=Prop([{1},{1,2},{1,-2}],Work())
    assert p.simplify()=={frozenset([1])}
    rng=Random(729)
    for _ in range(500):
        def fact():
            n=rng.randrange(1,21)
            return rng.randrange(-5,6),n,rng.randrange(-15,15),rng.randrange(-20,21)
        x,y,d,e=fact(),fact(),fact(),fact()
        assert mult(quotient(x,d),d)==x
        assert mult(plus(quotient(x,d),quotient(y,d)),d)==plus(x,y)
        assert mult(mult(quotient(x,d),quotient(y,e)),mult(d,e))==mult(x,y)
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
