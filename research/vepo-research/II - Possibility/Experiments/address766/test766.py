from address766 import Index as Histogram,biased
from moments729 import *
def query(ix,y,n):
    if ix.bad:return None
    seq=biased(ix,2)[0]
    z=Histogram(seq)
    t=z.solve(ix,seq,y,n)
    if t:
        for d,c in t.items():
            for r in range(c):assert z.address(z.select(d,r))==(d,r)
            for r in [-1,c]:
                try:z.select(d,r)
                except ValueError:pass
                else:raise AssertionError("bad rank")
    return t
from random import Random
from test_source_effects import exhaustive
from itertools import product
def trial(args,grid,rng):
    allpairs=exhaustive(args,grid)
    expected={(d,f) for d,f in allpairs if not any(s==d and g<f for s,g in allpairs)}
    ix=Reform(args)
    if expected:
        seq=biased(ix,2)[0]
        z=Histogram(seq)
        t=z.solve(ix,seq)
        assert {(z.select(d,r),d) for d,c in t.items() for r in range(c)}==expected
    for d,f in expected:
        assert query(ix,d,set(range(len(args[-1])))-d)=={f:1}
    ids=list(range(len(args[-1])))
    tally=Counter(cases=1,effects=len(expected))
    for k in range(10):
        yes={i for i in ids if k and rng.randrange(6)==0}
        no={i for i in ids if k and rng.randrange(5)==0}
        feasible={(d,f) for d,f in expected if yes<=d and not no&d}
        goal=None
        if feasible:
            best=min(f for d,f in feasible)
            goal=Counter(f for d,f in feasible)
        assert query(ix,yes,no)==goal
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
            return n,rng.randrange(200),rng.randrange(15),rng.randrange(1,n+1)
        x,y,d,e=fact(),fact(),fact(),fact()
        assert mult(quotient(x,d),d)==x
        assert mult(combine(quotient(x,d),quotient(y,d),False),d)==combine(x,y,False)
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
