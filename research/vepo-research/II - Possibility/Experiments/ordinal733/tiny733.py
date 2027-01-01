from ordinal733 import *
from test_source_effects import exhaustive
from itertools import product

def trial(args,grid,rng):
    fee={}
    for d,f in exhaustive(args,grid):
        fee[d]=min(fee.get(d,f),f)
    ix=Codec(args)
    assert bool(ix.t)==bool(fee)
    w=Work()
    for best in [False,True]:
        goal={d:f for d,f in fee.items() if not best or f==min(fee.values())}
        out={}
        for j in range(len(goal)):
            k,d,v=ix.walk(best,w,rank=j)
            assert k==j and ix.walk(best,w,delta=d)==(k,d,v)
            out[d]=v
        assert out==goal
        for bad in [True,-1,len(goal)]:
            try:ix.walk(best,w,rank=bad)
            except ValueError:pass
            else:raise AssertionError("rank")
        for d in fee.keys()-goal.keys():
            try:ix.walk(best,w,delta=d)
            except ValueError:pass
            else:raise AssertionError("dominated")
    return Counter(cases=1,effects=len(fee),ties=len(goal))
def tiny():
    x={1:False,2:True}
    K=[(0,(t,TRUE),1) for t in (1,-1,1,2,-2)]
    grid=[{1:i,2:j} for i,j in product((True,False),repeat=2)]
    ix=Codec((x,set(),set(),{},K))
    assert ix.t==(4,4,0,1)
    try:ix.walk(False,Work(),delta={0})
    except ValueError:pass
    else:raise AssertionError("inconsistent aliases")
    for rank in range(4):
        t=ix.walk(False,Work(),rank=rank)
        assert t==ix.walk(False,Work(),delta=t[1])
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

    tally.update(trial(args,[{1:False},{1:True}],rng))
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
